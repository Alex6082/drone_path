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
class TimedCoordinates:
    """
    Known coordinates for a specific timestamp in the video.
    """
    coordinates: Coordinates
    video_time_seconds: float = 0


@dataclass(frozen=True)
class ReferencePoint:
    """
    Coordinates selected as the route correction anchor, with their source.
    """
    point: TimedCoordinates
    source: CoordinateSource

    @property
    def coordinates(self) -> Coordinates:
        return self.point.coordinates

    @property
    def video_time_seconds(self) -> float:
        return self.point.video_time_seconds
