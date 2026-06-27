from abc import ABC, abstractmethod
from pathlib import Path
import exiftool

from drone_path.coordinates.helpers import is_coordinates_valid
from drone_path.coordinates.models import (
    CoordinateSource,
    Coordinates,
    TimedCoordinates,
)


class CoordinateProvider(ABC):
    @property
    @abstractmethod
    def source(self) -> CoordinateSource:
        raise NotImplementedError

    @abstractmethod
    def get_coordinates_at(
            self,
            video_path: Path,
            video_time_seconds: float,
    ) -> TimedCoordinates | None:
        """
        Return known coordinates for a specific video timestamp, if this provider can resolve them.
        """
        raise NotImplementedError


class MetadataCoordinateProvider(CoordinateProvider):
    @property
    def source(self) -> CoordinateSource:
        return CoordinateSource.METADATA

    def get_coordinates_at(
            self,
            video_path: Path,
            video_time_seconds: float,
    ) -> TimedCoordinates | None:
        if video_time_seconds != 0:
            return None

        # Later this can be split into MetadataExtractor / GPSExtractor
        # if more metadata sources/formats need to be supported.
        coordinates = None

        with exiftool.ExifToolHelper() as et:
            metadata = et.get_metadata(str(video_path))
            if metadata:
                coordinates = self._parse_coordinates(metadata[0])

        if coordinates is None:
            return None

        return TimedCoordinates(
            coordinates=coordinates,
            video_time_seconds=0,
        )

    def _parse_coordinates(self, metadata: dict) -> Coordinates | None:
        """
        try to get coordinates from metadata.
        """
        # known exiftool format
        coordinates = self._build_coordinates(
            metadata.get("Composite:GPSLatitude"),
            metadata.get("Composite:GPSLongitude"),
        )
        if coordinates is not None:
            return coordinates

        for key, value in metadata.items():
            # try to find coordinates in other metadata fields
            if not self._looks_like_coordinate_pair_key(key):
                continue

            coordinates = self._parse_coordinate_pair(value)
            if coordinates is not None:
                return coordinates

        return None

    def _looks_like_coordinate_pair_key(self, key) -> bool:
        return "GPSPosition" in str(key) or "GPSCoord" in str(key)

    def _parse_coordinate_pair(self, value) -> Coordinates | None:
        if isinstance(value, str):
            parts = value.replace(",", " ").split()
        elif isinstance(value, (list, tuple)):
            parts = value
        else:
            return None

        if len(parts) < 2:
            return None

        return self._build_coordinates(parts[0], parts[1])

    def _build_coordinates(self, latitude, longitude) -> Coordinates | None:
        # Check if latitude and longitude are valid floats and within valid ranges
        try:
            lat = float(latitude)
            lon = float(longitude)
        except (TypeError, ValueError):
            return None

        if not is_coordinates_valid(lat, lon):
            return None

        return Coordinates(latitude=lat, longitude=lon)


class SubtitleCoordinateProvider(CoordinateProvider):
    @property
    def source(self) -> CoordinateSource:
        return CoordinateSource.SUBTITLES

    def get_coordinates_at(
            self,
            video_path: Path,
            video_time_seconds: float,
    ) -> TimedCoordinates | None:
        # TODO: Implement subtitle extraction.
        # Coordinates can be read from embedded subtitles for any known timestamp.

        return None
