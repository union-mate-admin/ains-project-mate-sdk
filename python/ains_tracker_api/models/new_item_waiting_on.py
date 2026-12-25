from enum import StrEnum


class NewItemWaitingOn(StrEnum):
    PERSON = "person"
    PROBLEM = "problem"

    def __str__(self) -> str:
        return str(self.value)
