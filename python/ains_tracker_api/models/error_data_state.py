from enum import StrEnum


class ErrorDataState(StrEnum):
    ACTIVE = "active"
    ENDED = "ended"
    GONE = "gone"
    STALE = "stale"

    def __str__(self) -> str:
        return str(self.value)
