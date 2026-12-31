"""The things that appear in the sky."""

from dataclasses import dataclass
from enum import StrEnum


class CloudMessage(StrEnum):
    """Visitors pick from this list. Free text would let anyone write on the profile."""

    SHIPPED = "shipped"
    FIXED = "fixed"
    LEARNING = "learning"
    CHAI = "chai"
    HELLO = "hello"


MESSAGE_TEXT = {
    CloudMessage.SHIPPED: "I shipped something",
    CloudMessage.FIXED: "I fixed a bug",
    CloudMessage.LEARNING: "I am learning",
    CloudMessage.CHAI: "Chai break",
    CloudMessage.HELLO: "Hello from afar",
}


@dataclass(frozen=True)
class Cloud:
    login: str
    message: CloudMessage
    # The issue that set this message. An older issue must never replace a newer one.
    issue: int


@dataclass(frozen=True)
class Edition:
    date: str
    headline: str
    link: str
