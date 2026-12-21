from enum import StrEnum


class AssignNextFilterStatusType1Item(StrEnum):
    BACKLOG = "backlog"
    DONE = "done"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    WAITING = "waiting"

    def __str__(self) -> str:
        return str(self.value)
