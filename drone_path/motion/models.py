from dataclasses import dataclass


@dataclass(frozen=True)
class MotionEstimate:
    """
    Estimated camera motion relative to the observed scene
    """
    dx_pixels: float
    dy_pixels: float
    rotation_radians: float


@dataclass(frozen=True)
class GroundMotion:
    """
    Represents ground motion in meters displacements along x and y axes.
    """
    dx_meters: float
    dy_meters: float
    rotation_radians: float


@dataclass(frozen=True)
class CameraGroundScale:
    """
    Parameters used to calculate ground motion from camera motion.
    """
    altitude_meters: float
    # how wide the camera sees from left to right (x axe)
    horizontal_fov_degrees: float


@dataclass(frozen=True)
class LocalTrajectoryPoint:
    # drone point in local coordinates
    timestamp_seconds: float
    x_meters: float
    y_meters: float
    heading_radians: float
