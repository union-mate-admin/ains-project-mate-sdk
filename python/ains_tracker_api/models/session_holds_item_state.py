from enum import StrEnum


class SessionHoldsItemState(StrEnum):
    ACTIVE = "active"
    STALE = "stale"

    def __str__(self) -> str:
        return str(self.value)
