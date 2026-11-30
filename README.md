# Intelligent University Course Registration and Automated Timetable Conflict Detection System

**Course:** Tech 315 - Theory of Computation  
**Institution:** Kings College, Westcliff University  
**Professor:** Kunwar  
**Team:** Subash Tiwari, Pratik Shrestha, Mausham Yadav

A console-based course registration simulation whose registration workflow is controlled by a
**Deterministic Finite Automaton (DFA)**. Students can browse courses, register, drop,
and view an automatically generated weekly timetable. The system checks prerequisites,
credit limits and timetable conflicts before confirming a registration.

![DFA for the Course Registration Workflow](docs/registration_dfa.png)

## Project progress

| Part | Status |
|------|--------|
| DFA design and implementation (`src/dfa.py`) | Done |
| Course and student database (JSON) | Done |
| Course selection, register and drop | Done |
| Prerequisite check and credit limit validation | Done |
| Weekly timetable generation | Done |
| Timetable conflict detection | Done |
| Interactive console application (`main.py`) | Done |
| Unit tests (DFA, timetable, registration) | Done (29 tests) |
| CFG demonstration (registration command grammar) | Planned |
| PDA demonstration (stack-based prerequisite checking) | Planned |
| Turing Machine demonstration | Planned |
| Final system testing and error report | Planned |
| Final documentation and presentation | Planned |

**Current completion: about 40%.** See [docs/PROGRESS.md](docs/PROGRESS.md) for details.

## How the DFA is used

For every registration request the engine creates a new DFA in state `S` (Idle) and feeds it
one event per check:

```
S --sel--> C --info_ok--> V --pre_ok--> P --cred_ok--> L --free--> T --confirm--> R
```

- `info_bad`, `pre_bad`, `cred_bad` or `clash` send the request to the **Rejected** state (`REJ`).
- Any event that is not allowed in the current state (for example `confirm` before the
  checks, or `drop` while idle) sends the DFA to the **Invalid Sequence** state (`ERR`).
- `R` (Registered) and `X` (Dropped) are the accepting states. A registered course can be
  dropped with `R --drop--> X`.

## Requirements

- Python 3.8 or newer. No external libraries are needed.

## Run the application

```bash
python main.py
```

Sample student IDs: `S001`, `S002`, `S003`.

## Run the tests

```bash
python -m unittest discover -s tests -t . -v
```

## Project structure

```
course-registration-system/
├── main.py                  # interactive console application
├── src/
│   ├── dfa.py               # DFA states, transitions, run/trace
│   ├── models.py            # Course, TimeSlot, Student
│   ├── database.py          # loads/saves the JSON data
│   ├── validators.py        # info, prerequisite and credit-limit checks
│   ├── timetable.py         # timetable generation and conflict detection
│   └── registration.py      # registration engine driven by the DFA
├── data/
│   ├── courses.json         # sample course catalogue
│   └── students.json        # sample students
├── tests/                   # unit tests
└── docs/
    ├── registration_dfa.png # DFA diagram (Figure 1)
    └── PROGRESS.md          # progress report
```

## Team responsibilities

| Member | Responsibility |
|--------|----------------|
| Mausham Yadav | Project coordination, DFA design and workflow |
| Pratik Shrestha | Database, application, timetable and conflict detection |
| Subash Tiwari | CFG / PDA / Turing Machine demos, testing, documentation |
