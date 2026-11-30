"""models.py - simple data classes for courses, time slots and students."""

from dataclasses import dataclass, field
from typing import List


def time_to_minutes(text):
    """Convert 'HH:MM' (24h) into minutes after midnight."""
    hours, minutes = text.split(":")
    return int(hours) * 60 + int(minutes)


@dataclass(frozen=True)
class TimeSlot:
    day: str    # "Mon", "Tue", ...
    start: str  # "09:00"
    end: str    # "10:30"

    @property
    def start_min(self):
        return time_to_minutes(self.start)

    @property
    def end_min(self):
        return time_to_minutes(self.end)

    def __str__(self):
        return f"{self.day} {self.start}-{self.end}"


@dataclass
class Course:
    code: str
    title: str
    credits: int
    prerequisites: List[str] = field(default_factory=list)
    schedule: List[TimeSlot] = field(default_factory=list)

    def __str__(self):
        return f"{self.code} - {self.title} ({self.credits} cr)"


@dataclass
class Student:
    student_id: str
    name: str
    completed: List[str] = field(default_factory=list)   # courses already passed
    registered: List[str] = field(default_factory=list)  # currently registered
