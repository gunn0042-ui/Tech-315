import unittest

from src.dfa import DFA, accepts

HAPPY = ["sel", "info_ok", "pre_ok", "cred_ok", "free", "confirm"]


class TestDFA(unittest.TestCase):
    def test_starts_in_idle(self):
        self.assertEqual(DFA().state, "S")

    def test_happy_path_registers(self):
        d = DFA()
        d.run(HAPPY)
        self.assertEqual(d.state, "R")
        self.assertTrue(d.is_accepting())

    def test_register_then_drop(self):
        d = DFA()
        d.run(HAPPY + ["drop"])
        self.assertEqual(d.state, "X")
        self.assertTrue(d.is_accepting())

    def test_each_rejection_edge(self):
        cases = [
            (["sel", "info_bad"], "REJ"),
            (["sel", "info_ok", "pre_bad"], "REJ"),
            (["sel", "info_ok", "pre_ok", "cred_bad"], "REJ"),
            (["sel", "info_ok", "pre_ok", "cred_ok", "clash"], "REJ"),
        ]
        for events, expected in cases:
            with self.subTest(events=events):
                d = DFA()
                d.run(events)
                self.assertEqual(d.state, expected)
                self.assertFalse(d.is_accepting())

    def test_confirm_before_checks_is_invalid(self):
        d = DFA()
        d.run(["sel", "confirm"])
        self.assertEqual(d.state, "ERR")

    def test_skipping_a_check_is_invalid(self):
        d = DFA()
        d.run(["sel", "info_ok", "cred_ok"])  # skipped prerequisite check
        self.assertEqual(d.state, "ERR")

    def test_unknown_event_is_invalid(self):
        d = DFA()
        d.step("banana")
        self.assertEqual(d.state, "ERR")

    def test_drop_from_idle_is_invalid(self):
        d = DFA()
        d.step("drop")
        self.assertEqual(d.state, "ERR")

    def test_sinks_absorb_everything(self):
        rej = DFA()
        rej.run(["sel", "info_bad", "sel", "confirm", "drop"])
        self.assertEqual(rej.state, "REJ")
        err = DFA()
        err.run(["drop", "sel", "info_ok"])
        self.assertEqual(err.state, "ERR")

    def test_extra_event_after_registered_is_invalid(self):
        d = DFA()
        d.run(HAPPY + ["sel"])
        self.assertEqual(d.state, "ERR")

    def test_accepts_helper(self):
        self.assertTrue(accepts(HAPPY))
        self.assertFalse(accepts(["sel", "info_bad"]))
        self.assertFalse(accepts([]))

    def test_trace_text(self):
        d = DFA()
        d.run(["sel", "info_ok"])
        self.assertEqual(d.trace(), "S --sel--> C --info_ok--> V")


if __name__ == "__main__":
    unittest.main()
