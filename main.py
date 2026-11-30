"""
main.py - interactive console application for the course registration system.

Run with:   python main.py
"""

from src import timetable
from src.database import Database
from src.dfa import STATES
from src.registration import RegistrationSystem


def show_courses(db):
    print("\nAVAILABLE COURSES")
    print("-" * 78)
    for c in db.list_courses():
        prereq = ", ".join(c.prerequisites) if c.prerequisites else "none"
        times = "; ".join(str(s) for s in c.schedule)
        print(f"{c.code:<7} {c.title:<28} {c.credits} cr | prereq: {prereq}")
        print(f"        {times}")


def show_student(system, student):
    courses = system.registered_courses(student)
    total = sum(c.credits for c in courses)
    print(f"\n{student.name} ({student.student_id})")
    print(f"Completed : {', '.join(student.completed) or 'none'}")
    print(f"Registered: {', '.join(student.registered) or 'none'}  [{total}/{system.max_credits} credits]")


def print_result(result):
    print("\n" + ("[OK]  " if result.success else "[REJECTED]  ") + result.message)
    print("DFA trace :", result.trace)
    print("Final state:", result.final_state, "-", STATES[result.final_state])


def login(db):
    while True:
        sid = input("Enter student ID (e.g. S001) or 'q' to quit: ").strip()
        if sid.lower() == "q":
            return None
        student = db.get_student(sid)
        if student:
            return student
        print("Student not found. Try again.")


def main():
    db = Database()
    system = RegistrationSystem(db)
    print("=" * 60)
    print(" University Course Registration & Timetable Conflict System")
    print("=" * 60)

    student = login(db)
    if student is None:
        return

    menu = (
        "\n1. Browse courses\n2. Register for a course\n3. Drop a course\n"
        "4. View weekly timetable\n5. My registration summary\n6. Switch student\n0. Exit"
    )
    while True:
        print(menu)
        choice = input("Choose: ").strip()
        if choice == "1":
            show_courses(db)
        elif choice == "2":
            code = input("Course code to register: ")
            print_result(system.register(student.student_id, code))
        elif choice == "3":
            code = input("Course code to drop: ")
            print_result(system.drop(student.student_id, code))
        elif choice == "4":
            print("\n" + timetable.format_timetable(system.registered_courses(student)))
        elif choice == "5":
            show_student(system, student)
        elif choice == "6":
            new = login(db)
            if new:
                student = new
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
