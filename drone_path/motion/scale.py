import math

from drone_path.motion.models import CameraGroundScale, MotionEstimate, GroundMotion


class GroundMotionConverter:
    """
    Converts motion from image space to ground space. (pixels to meters)

    Simplified assumptions:
        - flat ground
        - constant altitude
        - camera pitch is not compensated
    """

    def __init__(self, frame_width_pixels: int) -> None:
        self._frame_width_pixels = frame_width_pixels

    def _calculate_ground_width_meters(self, camera_ground_scale: CameraGroundScale) -> float:
        """
        Calculates ground width in meters that is visible on the frame
        based on altitude and horizontal fov.
        :return:
        """
        horizontal_fov_radians = math.radians(
            camera_ground_scale.horizontal_fov_degrees
        )

        return 2 * camera_ground_scale.altitude_meters * math.tan(
            horizontal_fov_radians / 2
        )

    def _calculate_meters_per_pixel(self, camera_ground_scale: CameraGroundScale) -> float:
        """
        Calculates meters per pixel in x direction
        :return:
        """
        ground_width_meters = self._calculate_ground_width_meters(camera_ground_scale)
        return ground_width_meters / self._frame_width_pixels

    def convert(
            self,
            motion_estimate: MotionEstimate,
            camera_ground_scale: CameraGroundScale,
    ) -> GroundMotion:
        meters_per_pixel = self._calculate_meters_per_pixel(camera_ground_scale)

        return GroundMotion(
            dx_meters=motion_estimate.dx_pixels * meters_per_pixel,
            dy_meters=motion_estimate.dy_pixels * meters_per_pixel,
            total_dx_meters=motion_estimate.total_dx_pixels * meters_per_pixel,
            total_dy_meters=motion_estimate.total_dy_pixels * meters_per_pixel,
        )
