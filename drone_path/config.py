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
    include_reference_trajectory: bool = True

    initial_altitude_meters: float = 70.0
    initial_yaw_degrees: float = 0.0
    # DJI convention: 0 degrees is horizontal, -90 degrees is straight down.
    camera_pitch_degrees: float = -5.0
    # mavic mini spec diagonal = 83 degrees, for 16:9 it would be around 74
    horizontal_fov_degrees: float = 74.0

    # Camera pitch is currently stored but not used for perspective compensation.
    # camera_pitch_degrees: float | None = None

    def __post_init__(self) -> None:
        if self.initial_altitude_meters <= 0:
            raise ValueError("initial_altitude_meters must be greater than 0.")

        if not 0 < self.horizontal_fov_degrees < 180:
            raise ValueError("horizontal_fov_degrees must be between 0 and 180.")

        if not -90 <= self.camera_pitch_degrees < 0:
            raise ValueError(
                "camera_pitch_degrees must be between -90 (inclusive) "
                "and 0 (exclusive)."
            )
