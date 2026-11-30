import unittest

from src.models import Course, TimeSlot
from src.timetable import (build_weekly_timetable, find_conflicts, format_timetable,
                           has_conflict, slots_overlap)


def course(code, *slots):
    return Course(code, code, 3, [], [TimeSlot(*s) for s in slots])


class TestTimetable(unittest.TestCase):
    def test_overlapping_slots_clash(self):
        self.assertTrue(slots_overlap(TimeSlot("Mon", "09:00", "10:30"),
                                      TimeSlot("Mon", "10:00", "11:30")))

    def test_back_to_back_is_not_a_clash(self):
        self.assertFalse(slots_overlap(TimeSlot("Mon", "09:00", "10:00"),
                                       TimeSlot("Mon", "10:00", "11:00")))

    def test_different_days_do_not_clash(self):
        self.assertFalse(slots_overlap(TimeSlot("Mon", "09:00", "10:30"),
                                       TimeSlot("Tue", "09:00", "10:30")))

    def test_contained_slot_clashes(self):
        self.assertTrue(slots_overlap(TimeSlot("Fri", "09:00", "12:00"),
                                      TimeSlot("Fri", "10:00", "11:00")))

    def test_find_conflicts(self):
        a = course("A", ("Mon", "09:00", "10:30"))
        b = course("B", ("Mon", "10:00", "11:30"))
        c = course("C", ("Tue", "09:00", "10:30"))
        self.assertTrue(has_conflict(b, [a]))
        self.assertFalse(has_conflict(c, [a, b]))
        self.assertEqual(len(find_conflicts(b, [a, c])), 1)

    def test_weekly_timetable_sorted(self):
        a = course("A", ("Mon", "13:00", "14:00"))
        b = course("B", ("Mon", "08:00", "09:00"), ("Wed", "08:00", "09:00"))
        table = build_weekly_timetable([a, b])
        self.assertEqual([e[2].code for e in table["Mon"]], ["B", "A"])
        self.assertIn("Wed", table)

    def test_format_empty(self):
        self.assertIn("empty", format_timetable([]))


if __name__ == "__main__":
    unittest.main()
