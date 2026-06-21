from collections.abc import Sequence
from pathlib import Path

from drone_path.coordinates.models import StartCoordinates
from drone_path.coordinates.providers import StartCoordinateProvider


class StartCoordinateDiscoveryService:
    """
    Try to extract start coordinates from video using specified providers
    """

    def __init__(self, providers: Sequence[StartCoordinateProvider]) -> None:
        self._providers = providers

    def discover(self, video_path: Path) -> list[StartCoordinates]:
        result = list()
        for provider in self._providers:
            start_coordinates = provider.get_start_coordinates(video_path)
            if start_coordinates.coordinates is not None:
                result.append(start_coordinates)
        return result
