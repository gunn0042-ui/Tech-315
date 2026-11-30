"""
registration.py - the registration engine.

The DFA controls the whole workflow. For every request the engine:
  1. creates a fresh DFA in state S (Idle),
  2. computes one event at a time with the validators / timetable checker,
  3. feeds that event to the DFA,
  4. stops as soon as the DFA reaches the Rejected state.
Registration only succeeds if the DFA finishes in the accepting state R.
"""

from dataclasses import dataclass, field
from typing import List

from . import timetable, validators
from .dfa import DFA


@dataclass
class RegistrationResult:
    success: bool
    final_state: str
    message: str
    trace: str
    steps: List[str] = field(default_factory=list)  # explanation of each check


class RegistrationSystem:
    def __init__(self, db, autosave=True, max_credits=validators.MAX_CREDITS):
        self.db = db
        self.autosave = autosave
        self.max_credits = max_credits

    # ---- helpers --------------------------------------------------------
    def registered_courses(self, student):
        return [self.db.courses[c] for c in student.registered if c in self.db.courses]

    def _save(self):
        if self.autosave:
            self.db.save_students()

    # ---- register -------------------------------------------------------
    def register(self, student_id, course_code):
        student = self.db.get_student(student_id)
        course = self.db.get_course(course_code)
        dfa = DFA()
        steps = []

        def finish(success, message):
            return RegistrationResult(success, dfa.state, message, dfa.trace(), steps)

        # S --sel--> C
        dfa.step("sel")
        steps.append("Course selected.")

        # C --info_ok / info_bad--> V / REJ
        registered = self.registered_courses(student) if student else []
        ok, reason = validators.check_info(student, course, registered)
        dfa.step("info_ok" if ok else "info_bad")
        steps.append(reason)
        if not ok:
            return finish(False, reason)

        # V --pre_ok / pre_bad--> P / REJ
        ok, reason = validators.check_prerequisites(student, course)
        dfa.step("pre_ok" if ok else "pre_bad")
        steps.append(reason)
        if not ok:
            return finish(False, reason)

        # P --cred_ok / cred_bad--> L / REJ
        ok, reason = validators.check_credit_limit(course, registered, self.max_credits)
        dfa.step("cred_ok" if ok else "cred_bad")
        steps.append(reason)
        if not ok:
            return finish(False, reason)

        # L --free / clash--> T / REJ
        conflicts = timetable.find_conflicts(course, registered)
        if conflicts:
            other, new_slot, old_slot = conflicts[0]
            reason = (f"Timetable clash: {course.code} ({new_slot}) overlaps "
                      f"{other.code} ({old_slot}).")
            dfa.step("clash")
            steps.append(reason)
            return finish(False, reason)
        dfa.step("free")
        steps.append("No timetable conflicts.")

        # T --confirm--> R
        dfa.step("confirm")
        student.registered.append(course.code)
        self._save()
        steps.append("Registration confirmed.")
        return finish(True, f"Successfully registered for {course.code} - {course.title}.")

    # ---- drop -----------------------------------------------------------
    def drop(self, student_id, course_code):
        student = self.db.get_student(student_id)
        course = self.db.get_course(course_code)
        if student is None or course is None or course.code not in student.registered:
            dfa = DFA()
            dfa.step("drop")  # dropping from Idle is an invalid sequence -> ERR
            return RegistrationResult(False, dfa.state,
                                      "Cannot drop: student is not registered for that course.",
                                      dfa.trace(), ["Invalid drop request."])
        # A registered course sits in state R; the 'drop' event takes it to X.
        dfa = DFA(start="R")
        dfa.step("drop")
        student.registered.remove(course.code)
        self._save()
        return RegistrationResult(True, dfa.state,
                                  f"Dropped {course.code} - {course.title}.",
                                  dfa.trace(), ["Course dropped."])
