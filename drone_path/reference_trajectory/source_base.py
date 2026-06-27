from abc import ABC, abstractmethod
from pathlib import Path

from drone_path.coordinates import TimedCoordinates


class ReferenceTrajectorySource(ABC):
    @abstractmethod
    def get_reference_trajectory(
            self,
            video_path: Path,
            limit_to_seconds: float | None = None,
    ) -> list[TimedCoordinates]:
        raise NotImplementedError
