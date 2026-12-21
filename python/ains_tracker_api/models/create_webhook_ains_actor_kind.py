from enum import StrEnum


class CreateWebhookAINSActorKind(StrEnum):
    AGENT = "agent"
    PERSON = "person"

    def __str__(self) -> str:
        return str(self.value)
