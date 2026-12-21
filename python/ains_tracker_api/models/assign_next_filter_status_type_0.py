from enum import StrEnum


class AssignNextFilterStatusType0(StrEnum):
    BACKLOG = "backlog"
    DONE = "done"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    WAITING = "waiting"

    def __str__(self) -> str:
        return str(self.value)
