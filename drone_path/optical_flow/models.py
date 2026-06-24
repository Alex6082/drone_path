from dataclasses import dataclass

@dataclass
class OpticalFlowResult:
    """
    Result of the optical flow calculation.
    """
    dx_pixels: float # displacement by X axis, pixels, X → right
    dy_pixels: float # displacement by Y axis, pixels, Y → down
