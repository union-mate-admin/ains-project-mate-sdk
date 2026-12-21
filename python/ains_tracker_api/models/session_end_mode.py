from enum import StrEnum


class SessionEndMode(StrEnum):
    KEEP = "keep"
    RELEASE = "release"

    def __str__(self) -> str:
        return str(self.value)
