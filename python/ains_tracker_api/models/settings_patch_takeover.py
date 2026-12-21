from enum import StrEnum


class SettingsPatchTakeover(StrEnum):
    OPEN = "open"
    STALE_ONLY = "stale_only"

    def __str__(self) -> str:
        return str(self.value)
