"""
validators.py - the checks that produce the DFA input events.

Each check returns (ok: bool, reason: str).
  check_info          -> info_ok / info_bad
  check_prerequisites -> pre_ok  / pre_bad
  check_credit_limit  -> cred_ok / cred_bad
"""

MAX_CREDITS = 18  # maximum credits a student may hold in one term


def check_info(student, course, registered_courses):
    """Student and course must exist and the course must not be registered already."""
    if student is None:
        return False, "Student ID not found."
    if course is None:
        return False, "Course code not found."
    if course.code in student.registered:
        return False, f"Already registered for {course.code} (duplicate registration)."
    if course.code in student.completed:
        return False, f"{course.code} was already completed."
    return True, "Student and course information is valid."


def check_prerequisites(student, course):
    """Every prerequisite of the course must be in the student's completed list."""
    missing = [p for p in course.prerequisites if p not in student.completed]
    if missing:
        return False, "Missing prerequisite(s): " + ", ".join(missing)
    return True, "All prerequisites satisfied."


def check_credit_limit(course, registered_courses, max_credits=MAX_CREDITS):
    """Current credits + this course must not exceed the maximum credit limit."""
    current = sum(c.credits for c in registered_courses)
    total = current + course.credits
    if total > max_credits:
        return False, f"Credit limit exceeded: {current} + {course.credits} = {total} > {max_credits}."
    return True, f"Credit limit OK ({total}/{max_credits})."
