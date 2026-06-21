from abc import ABC, abstractmethod
from pathlib import Path

from drone_path.coordinates.models import (
    CoordinateSource,
    ReferencePoint,
)


class CoordinateProvider(ABC):
    @property
    @abstractmethod
    def source(self) -> CoordinateSource:
        raise NotImplementedError


class StartCoordinateProvider(ABC):
    @abstractmethod
    def get_start_coordinates(self, video_path: Path) -> ReferencePoint:
        """
        Return this provider's start-coordinate lookup result.
        coordinates=None means this provider did not find start coordinates.
        """
        raise NotImplementedError


class MetadataStartCoordinateProvider(CoordinateProvider, StartCoordinateProvider):
    @property
    def source(self) -> CoordinateSource:
        return CoordinateSource.METADATA

    def get_start_coordinates(self, video_path: Path) -> ReferencePoint:
        # TODO: Implement extraction via exiftool. ?

        return ReferencePoint(source=self.source, video_time_seconds=0)


class SubtitleStartCoordinateProvider(CoordinateProvider, StartCoordinateProvider):
    @property
    def source(self) -> CoordinateSource:
        return CoordinateSource.SUBTITLES

    def get_start_coordinates(self, video_path: Path) -> ReferencePoint:
        # TODO: Implement subtitle extraction.
        # Coordinates can be read from embedded subtitles

        return ReferencePoint(source=self.source, video_time_seconds=0)
