from enum import StrEnum


class ItemPatchWaitingOnType0(StrEnum):
    PERSON = "person"
    PROBLEM = "problem"

    def __str__(self) -> str:
        return str(self.value)
