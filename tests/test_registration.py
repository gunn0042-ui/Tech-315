import os
import shutil
import tempfile
import unittest

from src.database import DEFAULT_DATA_DIR, Database
from src.registration import RegistrationSystem


class TestRegistration(unittest.TestCase):
    def setUp(self):
        # work on a throw-away copy so the real data files are never changed
        self.tmp = tempfile.mkdtemp()
        for name in ("courses.json", "students.json"):
            shutil.copy(os.path.join(DEFAULT_DATA_DIR, name), self.tmp)
        self.db = Database(self.tmp)
        self.system = RegistrationSystem(self.db, autosave=False)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_successful_registration(self):
        r = self.system.register("S001", "CS201")  # S001 completed CS101
        self.assertTrue(r.success)
        self.assertEqual(r.final_state, "R")
        self.assertIn("CS201", self.db.get_student("S001").registered)
        self.assertEqual(r.trace, "S --sel--> C --info_ok--> V --pre_ok--> P "
                                  "--cred_ok--> L --free--> T --confirm--> R")

    def test_missing_prerequisite_rejected(self):
        r = self.system.register("S003", "CS201")  # S003 completed nothing
        self.assertFalse(r.success)
        self.assertEqual(r.final_state, "REJ")
        self.assertIn("CS101", r.message)
        self.assertEqual(self.db.get_student("S003").registered, [])

    def test_duplicate_registration_rejected(self):
        self.system.register("S001", "CS201")
        r = self.system.register("S001", "CS201")
        self.assertFalse(r.success)
        self.assertIn("duplicate", r.message.lower())

    def test_unknown_student_and_course(self):
        self.assertEqual(self.system.register("S999", "CS101").final_state, "REJ")
        self.assertEqual(self.system.register("S001", "ZZZ999").final_state, "REJ")

    def test_timetable_clash_rejected(self):
        self.assertTrue(self.system.register("S001", "CS201").success)   # Mon/Wed 09:00-10:30
        r = self.system.register("S001", "CS202")                        # Mon/Wed 10:00-11:30
        self.assertFalse(r.success)
        self.assertEqual(r.final_state, "REJ")
        self.assertIn("clash", r.message.lower())
        self.assertNotIn("CS202", self.db.get_student("S001").registered)

    def test_credit_limit_rejected(self):
        small = RegistrationSystem(self.db, autosave=False, max_credits=5)
        self.assertTrue(small.register("S001", "CS201").success)   # 4 credits
        r = small.register("S001", "ENG101")                       # 4 + 3 > 5
        self.assertFalse(r.success)
        self.assertIn("Credit limit", r.message)

    def test_drop_course(self):
        self.system.register("S001", "CS201")
        r = self.system.drop("S001", "CS201")
        self.assertTrue(r.success)
        self.assertEqual(r.final_state, "X")
        self.assertEqual(self.db.get_student("S001").registered, [])

    def test_drop_unregistered_course_is_invalid(self):
        r = self.system.drop("S001", "CS201")
        self.assertFalse(r.success)
        self.assertEqual(r.final_state, "ERR")

    def test_dropping_frees_the_time_slot(self):
        self.system.register("S001", "CS201")
        self.system.drop("S001", "CS201")
        self.assertTrue(self.system.register("S001", "CS202").success)

    def test_real_data_files_untouched(self):
        # autosave is off, so the shipped students.json must still be empty-registered
        fresh = Database()
        self.assertEqual(fresh.get_student("S001").registered, [])


if __name__ == "__main__":
    unittest.main()
