from enum import StrEnum


class EndSessionAINSActorKind(StrEnum):
    AGENT = "agent"
    PERSON = "person"

    def __str__(self) -> str:
        return str(self.value)
