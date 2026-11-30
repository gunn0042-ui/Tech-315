# Progress Report - 40% Coding Milestone

Project: Intelligent University Course Registration and Automated Timetable Conflict Detection System

## Completed so far

| Task (from the project plan) | Owner | Status | Where |
|------------------------------|-------|--------|-------|
| Define goals, scope and requirements | All | Done | Week 2 / Week 3 reports |
| Design DFA states, transitions and workflow | Mausham | Done | `src/dfa.py`, `docs/registration_dfa.png` |
| Design the course database and registration system | Pratik | Done | `src/models.py`, `src/database.py`, `data/` |
| Interactive application and course selection | Pratik | Done | `main.py`, `src/registration.py` |
| Timetable generation and conflict detection | Pratik | Done | `src/timetable.py` |
| Prerequisite check and credit limit validation | Pratik | Done | `src/validators.py` |
| Initial testing | Subash, Pratik | Done | `tests/` (29 passing tests) |

## Features working now

- Browse the course catalogue (10 sample courses with prerequisites and schedules).
- Register for a course. The DFA controls every step: select, verify student and course,
  check prerequisites, check credit limit (maximum 18), check timetable, confirm.
- Rejection with a clear reason, plus the DFA trace of the request
  (for example `S --sel--> C --info_ok--> V --pre_bad--> REJ`).
- Duplicate registrations are blocked.
- Drop a registered course (`R --drop--> X`); dropping frees its time slots.
- Weekly timetable generated from the registered courses.
- Timetable conflict detection, including partial overlaps. Back-to-back classes are allowed.

## Remaining work (about 60%)

1. CFG demonstration: a parser for `REGISTER StudentID CourseCode` and `DROP StudentID CourseCode` commands.
2. PDA demonstration: stack-based prerequisite chain checking.
3. Turing Machine demonstration: tape-based processing of a registration request.
4. Hook the command parser into the application.
5. Full system testing, error list and fixes.
6. Final documentation and presentation.
7. Final review by all members.

## How to verify

```bash
python -m unittest discover -s tests -t . -v   # 29 tests should pass
python main.py                                 # try S001 and register CS201, then CS202 (clash)
```
