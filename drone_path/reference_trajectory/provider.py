from pathlib import Path

from drone_path.coordinates import TimedCoordinates
from drone_path.reference_trajectory.source_base import ReferenceTrajectorySource


class ReferenceTrajectoryProvider:
    def __init__(self, sources: list[ReferenceTrajectorySource]):
        self._sources = sources

    def get_reference_trajectory(
            self,
            video_path: Path,
        limit_to_seconds: float | None = None,
    ) -> list[TimedCoordinates]:
        for source in self._sources:
            trajectory = source.get_reference_trajectory(
                video_path,
                limit_to_seconds=limit_to_seconds,
            )
            if trajectory:
                return trajectory

        return []
