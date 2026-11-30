"""timetable.py - weekly timetable generation and scheduling conflict detection."""

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def slots_overlap(a, b):
    """Two slots clash if they are on the same day and their times overlap.
    Back-to-back classes (one ends exactly when the other starts) do NOT clash."""
    return a.day == b.day and a.start_min < b.end_min and b.start_min < a.end_min


def find_conflicts(new_course, registered_courses):
    """Return a list of (existing_course, new_slot, existing_slot) that overlap."""
    conflicts = []
    for existing in registered_courses:
        for new_slot in new_course.schedule:
            for old_slot in existing.schedule:
                if slots_overlap(new_slot, old_slot):
                    conflicts.append((existing, new_slot, old_slot))
    return conflicts


def has_conflict(new_course, registered_courses):
    return len(find_conflicts(new_course, registered_courses)) > 0


def build_weekly_timetable(courses):
    """Return {day: [(start, end, course), ...]} sorted by start time."""
    table = {}
    for course in courses:
        for slot in course.schedule:
            table.setdefault(slot.day, []).append((slot.start, slot.end, course))
    for day in table:
        table[day].sort(key=lambda entry: entry[0])
    return table


def format_timetable(courses):
    """Return the weekly timetable as printable text."""
    table = build_weekly_timetable(courses)
    if not table:
        return "(No registered courses - timetable is empty.)"
    lines = ["WEEKLY TIMETABLE", "=" * 52]
    for day in DAYS:
        if day in table:
            lines.append(day)
            for start, end, course in table[day]:
                lines.append(f"   {start}-{end}  {course.code:<7} {course.title}")
    return "\n".join(lines)
