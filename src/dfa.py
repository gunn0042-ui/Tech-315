"""
dfa.py - Deterministic Finite Automaton for the course registration workflow.

Implements Figure 1 of the project report (DFA for the Course Registration Workflow).

States
------
S    Idle                  (start state)
C    Course Selected
V    Student Verified
P    Prerequisites Met
L    Credit Limit OK
T    Timetable Clear
R    Registered            (accepting)
X    Dropped               (accepting)
REJ  Rejected              (sink - absorbs every event)
ERR  Invalid Sequence      (sink - absorbs every event)

Alphabet
--------
sel, info_ok, info_bad, pre_ok, pre_bad, cred_ok, cred_bad,
free, clash, confirm, drop

Every (state, event) pair that is not listed in TRANSITIONS goes to ERR
("all other events" in the diagram).
"""

STATES = {
    "S": "Idle",
    "C": "Course Selected",
    "V": "Student Verified",
    "P": "Prerequisites Met",
    "L": "Credit Limit OK",
    "T": "Timetable Clear",
    "R": "Registered",
    "X": "Dropped",
    "REJ": "Rejected",
    "ERR": "Invalid Sequence",
}

START_STATE = "S"
ACCEPTING_STATES = {"R", "X"}
SINK_STATES = {"REJ", "ERR"}

ALPHABET = {
    "sel", "info_ok", "info_bad",
    "pre_ok", "pre_bad",
    "cred_ok", "cred_bad",
    "free", "clash",
    "confirm", "drop",
}

# Transition function delta(state, event) -> state   (the solid arrows in Figure 1)
TRANSITIONS = {
    ("S", "sel"): "C",
    ("C", "info_ok"): "V",
    ("C", "info_bad"): "REJ",
    ("V", "pre_ok"): "P",
    ("V", "pre_bad"): "REJ",
    ("P", "cred_ok"): "L",
    ("P", "cred_bad"): "REJ",
    ("L", "free"): "T",
    ("L", "clash"): "REJ",
    ("T", "confirm"): "R",
    ("R", "drop"): "X",
}


class DFA:
    """A deterministic finite automaton that walks one registration request."""

    def __init__(self, start=START_STATE):
        if start not in STATES:
            raise ValueError(f"Unknown start state: {start!r}")
        self.start = start
        self.state = start
        self.history = []  # list of (from_state, event, to_state)

    # ---- core behaviour -------------------------------------------------
    def step(self, event):
        """Read one event, move to the next state and return it."""
        if self.state in SINK_STATES:
            nxt = self.state  # REJ / ERR: "any event" loops on itself
        else:
            nxt = TRANSITIONS.get((self.state, event), "ERR")
        self.history.append((self.state, event, nxt))
        self.state = nxt
        return nxt

    def run(self, events):
        """Feed a whole sequence of events and return the final state."""
        for event in events:
            self.step(event)
        return self.state

    # ---- helpers --------------------------------------------------------
    def is_accepting(self):
        return self.state in ACCEPTING_STATES

    def is_rejected(self):
        return self.state == "REJ"

    def is_error(self):
        return self.state == "ERR"

    def state_name(self):
        return STATES[self.state]

    def trace(self):
        """Human readable trace, e.g. 'S --sel--> C --info_ok--> V'."""
        if not self.history:
            return self.start
        text = self.history[0][0]
        for _, event, to_state in self.history:
            text += f" --{event}--> {to_state}"
        return text


def accepts(events, start=START_STATE):
    """True if the event string ends in an accepting state (R or X)."""
    return DFA(start).run(events) in ACCEPTING_STATES


if __name__ == "__main__":
    demo = DFA()
    demo.run(["sel", "info_ok", "pre_ok", "cred_ok", "free", "confirm"])
    print(demo.trace())
    print("Final state:", demo.state, "-", demo.state_name())
    print("Accepted:", demo.is_accepting())
