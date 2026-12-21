from enum import StrEnum


class HistoryEntryKind(StrEnum):
    ASSIGNED = "assigned"
    CHANGED = "changed"
    COMMENTED = "commented"
    CREATED = "created"
    EXPIRED = "expired"
    HANDOFF = "handoff"
    RELEASED = "released"
    REMOVED = "removed"
    REPAIRED = "repaired"
    TAKEN_OVER = "taken_over"

    def __str__(self) -> str:
        return str(self.value)
