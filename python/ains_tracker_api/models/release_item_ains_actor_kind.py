from enum import StrEnum


class ReleaseItemAINSActorKind(StrEnum):
    AGENT = "agent"
    PERSON = "person"

    def __str__(self) -> str:
        return str(self.value)
