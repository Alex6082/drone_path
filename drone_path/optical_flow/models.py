from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class OpticalFlowResult:
    """
     Result of the optical flow calculation

    rotation_radians - Relative image rotation from previous frame to current frame.
    Positive means clockwise image rotation.

    previous_inlier_points/current_inlier_points contain matching RANSAC inliers
    in image pixel coordinates, shaped as (N, 2).
    """
    dx_pixels: float  # X → right
    dy_pixels: float  # Y → down
    rotation_radians: float
    previous_inlier_points: np.ndarray
    current_inlier_points: np.ndarray
