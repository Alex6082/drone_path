from dataclasses import dataclass


@dataclass(frozen=True)
class OpticalFlowResult:
    """
     Result of the optical flow calculation

    rotation_radians - is the relative rotation of the camera between two frames in radians.
    a positive value represents a clockwise image rotation
    a negative - counter-clockwise
    """
    dx_pixels: float  # X → right
    dy_pixels: float  # Y → down
    rotation_radians: float
