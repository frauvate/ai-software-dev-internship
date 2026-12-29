# classes_practice.py
"""Practice classes, objects, attributes, and methods."""


class StudySession:
    """A single study session on one topic."""

    # Class attribute: shared by all objects
    minutes_per_hour = 60

    def __init__(self, topic, minutes):
        # Instance attributes: separate for each object
        self.topic = topic
        self.minutes = minutes

    def extend(self, extra_minutes):
        """Add more time to the session."""
        self.minutes += extra_minutes

    def hours(self):
        """Return the length of the session in hours."""
        return self.minutes / self.minutes_per_hour

    @classmethod
    def from_text(cls, text):
        """Create a session from text such as 'Classes, 90'."""
        topic, minutes = text.split(",")
        return cls(topic.strip(), int(minutes))

    @staticmethod
    def is_valid_length(minutes):
        """Return True if the length fits into one day."""
        return 0 < minutes <= 24 * 60

    def __str__(self):
        return f"{self.topic} ({self.minutes} min)"

    def __repr__(self):
        return f"StudySession({self.topic!r}, {self.minutes!r})"

    def __eq__(self, other):
        if not isinstance(other, StudySession):
            return NotImplemented
        return (self.topic, self.minutes) == (other.topic, other.minutes)


def main():
    """Run the practice examples."""
    first = StudySession("Classes", 60)
    second = StudySession.from_text("Inheritance, 90")

    first.extend(30)
    print(first)
    print(f"Length in hours: {first.hours()}")
    print([first, second])

    print(f"Same content: {first == StudySession('Classes', 90)}")
    print(f"Same object: {first is StudySession('Classes', 90)}")
    print(f"Is 2000 minutes valid? {StudySession.is_valid_length(2000)}")


if __name__ == "__main__":
    main()
