from enum import StrEnum


class ItemPatchAssigneeKindType0(StrEnum):
    AGENT = "agent"
    PERSON = "person"

    def __str__(self) -> str:
        return str(self.value)
