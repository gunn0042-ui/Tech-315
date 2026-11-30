"""database.py - loads and saves courses and students from JSON files."""

import json
import os

from .models import Course, Student, TimeSlot

DEFAULT_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


class Database:
    """A tiny JSON-backed 'database' for courses and students."""

    def __init__(self, data_dir=DEFAULT_DATA_DIR):
        self.data_dir = data_dir
        self.courses = {}   # code -> Course
        self.students = {}  # student_id -> Student
        self.load()

    # ---- loading --------------------------------------------------------
    def load(self):
        with open(os.path.join(self.data_dir, "courses.json"), encoding="utf-8") as f:
            for item in json.load(f):
                slots = [TimeSlot(**s) for s in item.get("schedule", [])]
                course = Course(
                    code=item["code"],
                    title=item["title"],
                    credits=item["credits"],
                    prerequisites=list(item.get("prerequisites", [])),
                    schedule=slots,
                )
                self.courses[course.code] = course

        with open(os.path.join(self.data_dir, "students.json"), encoding="utf-8") as f:
            for item in json.load(f):
                student = Student(
                    student_id=item["student_id"],
                    name=item["name"],
                    completed=list(item.get("completed", [])),
                    registered=list(item.get("registered", [])),
                )
                self.students[student.student_id] = student

    # ---- saving ---------------------------------------------------------
    def save_students(self):
        data = [
            {
                "student_id": s.student_id,
                "name": s.name,
                "completed": s.completed,
                "registered": s.registered,
            }
            for s in self.students.values()
        ]
        with open(os.path.join(self.data_dir, "students.json"), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    # ---- lookups --------------------------------------------------------
    def get_course(self, code):
        return self.courses.get(code.strip().upper())

    def get_student(self, student_id):
        return self.students.get(student_id.strip().upper())

    def list_courses(self):
        return sorted(self.courses.values(), key=lambda c: c.code)
