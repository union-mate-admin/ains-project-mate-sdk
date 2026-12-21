from enum import StrEnum


class ListSessionsState(StrEnum):
    ACTIVE = "active"
    ENDED = "ended"
    GONE = "gone"

    def __str__(self) -> str:
        return str(self.value)
