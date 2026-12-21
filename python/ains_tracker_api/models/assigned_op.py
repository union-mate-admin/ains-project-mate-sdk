from enum import StrEnum


class AssignedOp(StrEnum):
    ASSIGNED = "assigned"
    RENEWED = "renewed"
    TAKEN_OVER = "taken_over"

    def __str__(self) -> str:
        return str(self.value)
