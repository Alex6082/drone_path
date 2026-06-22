from dataclasses import dataclass
from pathlib import Path

from drone_path.coordinates import ReferencePoint


@dataclass(frozen=True)
class AppConfig:
    video_path: Path
    reference_point: ReferencePoint | None = None
    frame_step: int = 2
    resize_width: int = 640
    limit_to_seconds: float | None = None
    log_level: str = "INFO"
