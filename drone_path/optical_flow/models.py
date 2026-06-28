from dataclasses import dataclass


@dataclass(frozen=True)
class OpticalFlowResult:
    """
     Result of the optical flow calculation

    rotation_radians - Relative image rotation from previous frame to current frame.
    Positive means clockwise image rotation.
    """
    dx_pixels: float  # X → right
    dy_pixels: float  # Y → down
    rotation_radians: float
