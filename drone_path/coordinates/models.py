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
class ReferencePoint:
    """
    The application always processes the video from the first frame, but the geolocation anchor can be set at any known video timestamp.
    """
    source: CoordinateSource
    # seconds from video start
    # Mark the time of video to which coordinates is related
    video_time_seconds: float= 0
    coordinates: Coordinates | None = None
    # TODO: Add status / detailed message ?
    # status:
    # message: Optional[str] = None
