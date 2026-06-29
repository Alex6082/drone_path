import math

import numpy as np


class GroundPlaneProjector:
    """Project image pixels onto a flat ground"""

    def __init__(
            self,
            frame_width_pixels: int,
            frame_height_pixels: int,
            altitude_meters: float,
            horizontal_fov_degrees: float,
            camera_pitch_degrees: float,
            max_ground_distance_meters: float = 500.0,
    ) -> None:
        self._frame_width_pixels = frame_width_pixels
        self._frame_height_pixels = frame_height_pixels
        self._altitude_meters = altitude_meters
        self._max_ground_distance_meters = max_ground_distance_meters

        horizontal_fov_radians = math.radians(horizontal_fov_degrees)
        # camera focal length - distance between camera and image plane in pixels
        # how much the camera “scales” the world into a image
        # wide FOV -> camera sees more -> objects are smaller -> focal length in pixels is smaller
        # narrow FOV -> camera “zooms in” -> focal length in pixels is larger
        # used to construct a ray from the camera to the plane
        self._focal_length_pixels = (
            frame_width_pixels / (2.0 * math.tan(horizontal_fov_radians / 2.0))
        )
        # DJI gimbal pitch convention:
        #   0 degrees  = camera points forward / horizon
        #   -90 degrees = camera points straight down
        #
        # For ground-plane projection we use "pitch down" as a positive angle:
        #   0 degrees  = camera looks forward
        #   90 degrees = camera looks straight down
        #
        # a positive pitch_down rotates image rays from the forward direction toward the ground
        self._pitch_down_radians = math.radians(-camera_pitch_degrees)

    def project(self, image_points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """
        Return projected (right, forward) ground points and their validity mask.
        image_points: inlier points (N, 2) [x_pixel, y_pixel]
        """
        # edge case: Normalize input points to shape (N, 2):
        points = np.asarray(image_points, dtype=np.float64).reshape(-1, 2)

        # calculates how much the ray is deflected to the right/left from the camera's central direction
        # camera_x ~= tan(ray deflection angle)
        # angle = atan(camera_x)
        camera_x = (
            points[:, 0] - self._frame_width_pixels / 2.0 # move zero coordinates to the center of the frame
        ) / self._focal_length_pixels # and convert to ray direction
        camera_y = (
            points[:, 1] - self._frame_height_pixels / 2.0
        ) / self._focal_length_pixels

        # pitch_down = 0° (forward) -> cos = 1, sin = 0
        # pitch_down = 90° (down) -> cos = 0, sin = 1
        pitch_cos = math.cos(self._pitch_down_radians)
        pitch_sin = math.sin(self._pitch_down_radians)

        # ray_* is the axis displacement for 1 “step” along the ray

        # right/left does not change from pitch
        ray_right = camera_x # x coord

        ray_forward = pitch_cos - camera_y * pitch_sin # y coord

        ray_up = -pitch_sin - camera_y * pitch_cos # z coord

        # ray_up < 0 - ray looks down and can cross the ground
        valid = ray_up < 0
        # not valid points will be 0
        scale = np.zeros_like(ray_up)
        # calculate how many steps along the ray are needed to reach the ground
        scale[valid] = -self._altitude_meters / ray_up[valid]

        # scales the ray to the ground plane to get the ground coordinates
        # got array of shape (N, 2) [[x,y]]
        ground_points = np.column_stack((
            ray_right * scale, # x
            ray_forward * scale, # y
        ))
        # calculate length of the vector (the distance from the camera to each point by the ground (Pythagorean theorem))
        # got array of shape (N, 1)
        ground_distances = np.linalg.norm(ground_points, axis=1)
        # 1d bool array - take only points that are within the max distance
        distance_valid = ground_distances <= self._max_ground_distance_meters
        # update the validity mask - invalidate points that are too far away
        valid = valid & distance_valid

        return ground_points, valid
