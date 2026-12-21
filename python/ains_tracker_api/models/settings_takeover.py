from enum import StrEnum


class SettingsTakeover(StrEnum):
    OPEN = "open"
    STALE_ONLY = "stale_only"

    def __str__(self) -> str:
        return str(self.value)
