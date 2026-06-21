from dataclasses import dataclass
from enum import Enum


class CoordinateSource(str, Enum):
    METADATA = "metadata"
    SUBTITLES = "subtitles"
    MANUAL = "manual"


@dataclass(frozen=True)
class Coordinates:
    latitude: float
    longitude: float


@dataclass(frozen=True)
class StartCoordinates:
    source: CoordinateSource
    coordinates: Coordinates | None = None
    # TODO: Add status / detailed message ?
    # status:
    # message: Optional[str] = None
