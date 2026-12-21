from enum import StrEnum


class AssignmentState(StrEnum):
    ACTIVE = "active"
    STALE = "stale"

    def __str__(self) -> str:
        return str(self.value)
