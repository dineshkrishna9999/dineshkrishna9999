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


class Scene(StrEnum):
    """Visitors direct the film with these scenes. A fixed list keeps the film safe for everyone."""

    HERO = "hero"
    SONG = "song"
    BUFFALO = "buffalo"
    POWER_CUT = "powercut"
    RAIN_FIGHT = "rainfight"
    TRAIN = "train"
    WEDDING = "wedding"
    INTERVAL = "interval"


# The Telugu title is for the screen. The English title is for everyone else.
SCENE_TITLE = {
    Scene.HERO: ("హీరో ఎంట్రీ", "Hero entry"),
    Scene.SONG: ("పొలంలో పాట", "Song in the fields"),
    Scene.BUFFALO: ("దారిలో గేదె", "Buffalo on the road"),
    Scene.POWER_CUT: ("కరెంట్ పోయింది!", "Power cut"),
    Scene.RAIN_FIGHT: ("వానలో ఫైట్", "Fight in the rain"),
    Scene.TRAIN: ("రైలు వచ్చింది", "The train arrives"),
    Scene.WEDDING: ("పెళ్లి బాజాలు", "Wedding drums"),
    Scene.INTERVAL: ("విశ్రాంతి", "Interval"),
}


@dataclass(frozen=True)
class Shot:
    """One scene of the film, and the visitor who directed it."""

    login: str
    scene: Scene
    number: int
    issue: int
