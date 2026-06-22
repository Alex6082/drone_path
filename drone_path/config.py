from dataclasses import dataclass
from pathlib import Path

from drone_path.coordinates import ReferencePoint


@dataclass(frozen=True)
class AppConfig:
    video_path: Path
    reference_point: ReferencePoint | None = None
    log_level: str = "INFO"
