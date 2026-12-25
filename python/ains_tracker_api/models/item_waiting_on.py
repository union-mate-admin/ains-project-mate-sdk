from enum import StrEnum


class ItemWaitingOn(StrEnum):
    PERSON = "person"
    PROBLEM = "problem"

    def __str__(self) -> str:
        return str(self.value)
