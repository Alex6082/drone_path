import logging
import math

import cv2
import numpy as np

from drone_path.motion.models import GroundMotion
from drone_path.motion.projection import GroundPlaneProjector
from drone_path.optical_flow.models import OpticalFlowResult

logger = logging.getLogger(__name__)


class MotionEstimator:
    def __init__(
            self,
            ground_plane_projector: GroundPlaneProjector,
            min_ground_inliers: int = 10,
    ) -> None:
        self._ground_plane_projector = ground_plane_projector
        self._min_ground_inliers = min_ground_inliers

    def update(self, optical_flow_result: OpticalFlowResult) -> GroundMotion | None:
        previous_ground, previous_valid = self._ground_plane_projector.project(
            optical_flow_result.previous_inlier_points
        )
        current_ground, current_valid = self._ground_plane_projector.project(
            optical_flow_result.current_inlier_points
        )
        valid = previous_valid & current_valid
        ground_points_count = int(valid.sum())

        logger.debug(
            "Ground projection: %s/%s point pairs are valid",
            ground_points_count,
            len(valid),
        )

        if ground_points_count < self._min_ground_inliers:
            return None

        # RANSAC rejects bad points (whose displacement is very different)
        scene_transform, inliers = cv2.estimateAffinePartial2D(
            previous_ground[valid],
            current_ground[valid],
            method=cv2.RANSAC,
            ransacReprojThreshold=1.0,
            maxIters=500,
            confidence=0.95,
            refineIters=5,
        )

        if scene_transform is None or inliers is None:
            return None
        ground_inliers_count = int(inliers.sum())
        logger.debug(
            "Ground motion: %s/%s projected point pairs are inliers",
            ground_inliers_count,
            ground_points_count,
        )
        if ground_inliers_count < self._min_ground_inliers:
            return None

        """
        scene_transform: np.array([
            [a, -b, tx],
            [b,  a, ty],
        ])
        a and b describes rotation and scale (a - scale, b - rotation)
        tx, ty - displacement
        """
        # get rotation (2,2)
        rotation_scale = scene_transform[
            :,  # all rows
            :2,  # columns 0 and 1
        ]
        # get translation (2,1)
        translation = scene_transform[
            :, # all rows
            2 # column 2
        ]
        determinant = float(np.linalg.det(rotation_scale))
        if determinant <= 0:
            return None

        scale = math.sqrt(determinant)
        rotation = rotation_scale / scale
        # get drone displacement
        camera_translation = -(rotation.T @ translation)

        sin_angle = float(rotation[1, 0])
        cos_angle = float(rotation[0, 0])

        camera_rotation = math.atan2(sin_angle, cos_angle)

        return GroundMotion(
            dx_meters=float(camera_translation[0]),
            dy_meters=float(camera_translation[1]),
            rotation_radians=camera_rotation,
        )
