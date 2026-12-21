from enum import StrEnum


class SessionEndState(StrEnum):
    ENDED = "ended"
    GONE = "gone"

    def __str__(self) -> str:
        return str(self.value)
