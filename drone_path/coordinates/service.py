from collections.abc import Sequence
from pathlib import Path

from drone_path.coordinates.models import ReferencePoint
from drone_path.coordinates.providers import CoordinateProvider


class ReferencePointResolver:
    """
    Resolve reference points from a video file, using a sequence of coordinate providers.
    """

    def __init__(self, providers: Sequence[CoordinateProvider]) -> None:
        self._providers = providers

    def resolve(
            self,
            video_path: Path,
            video_time_seconds: float = 0,
    ) -> list[ReferencePoint]:
        reference_points = []

        for provider in self._providers:
            coordinates = provider.get_coordinates_at(video_path, video_time_seconds)
            if coordinates is not None:
                reference_points.append(
                    ReferencePoint(point=coordinates, source=provider.source)
                )

        return reference_points
