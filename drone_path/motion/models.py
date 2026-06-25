from dataclasses import dataclass


@dataclass(frozen=True)
class MotionEstimate:
    dx_pixels: float
    dy_pixels: float
    total_dx_pixels: float
    total_dy_pixels: float
