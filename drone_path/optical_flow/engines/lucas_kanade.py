import logging
import math
from typing import Optional

import cv2
import numpy as np

from drone_path.frame_preprocessor import OpticalFlowFrame
from drone_path.optical_flow.engine import OpticalFlowEngine
from drone_path.optical_flow.models import OpticalFlowResult

logger = logging.getLogger(__name__)


class LucasKanadeOpticalFlow(OpticalFlowEngine):
    """
    Estimates image displacement between two grayscale frames
    using Lucas-Kanade Sparse Optical Flow.
    """

    def __init__(
            self,
            max_corners: int = 300,
            quality_level: float = 0.01,
            min_distance: int = 7,
            block_size: int = 7,
            min_tracking_success_rate: float = 0.3,
            window_size: int = 21,
            max_level: int = 3,
            ransac_reprojection_threshold: float = 3.0,
            min_affine_inliers: int = 10,
            min_affine_inlier_ratio: float = 0.4,
    ):
        """
        :param max_corners: goodFeaturesToTrack param: Maximum number of corners to track. Limit to use the best
        :param quality_level: goodFeaturesToTrack param:
            Limit corners by quality level.
            It is a percentage value, calculated from best the corner.
            0.01 means 1% of the best corner quality. Lower wont be used
        :param min_distance: goodFeaturesToTrack param:
            minimum distance between the corners.
        :param block_size: goodFeaturesToTrack param:
            size of the block used for computing the optical flow.
        :param min_tracking_success_rate: minimum ratio of successfully tracked points to consider the result valid.
        :param window_size: area size around the corner to find it new position.
        :param max_level: pyramid level used for the calculation.
        :param ransac_reprojection_threshold: Computes an optimal affine transformation between two 2D point sets.
        :param min_affine_inliers: minimum number of inliers to consider the result valid.
        :param min_affine_inlier_ratio: minimum ratio of inliers to consider the result valid.
        """
        self.max_corners = max_corners
        self.quality_level = quality_level
        self.min_distance = min_distance
        self.block_size = block_size
        self.min_tracking_success_rate = min_tracking_success_rate
        # RANSAC params - threshold between predited and real points to consider them as inliers (good matches)
        self.ransac_reprojection_threshold = ransac_reprojection_threshold
        self.min_affine_inliers = min_affine_inliers
        self.min_affine_inlier_ratio = min_affine_inlier_ratio

        # cv2.calcOpticalFlowPyrLK params
        # https://www.opencv.org.cn/opencvdoc/2.3.2/html/modules/video/doc/motion_analysis_and_object_tracking.html
        self._lk_params = dict(
            winSize=(window_size, window_size),
            maxLevel=max_level,
        )

    def calculate(
            self,
            previous_frame: OpticalFlowFrame,
            current_frame: OpticalFlowFrame,
    ) -> OpticalFlowResult | None:
        """
        Calculate optical flow between two frames.

        Returns None if there are not enough trackable points.
        """
        # search for good points to track in the previous frame
        # np.ndarray: [[[x, y]], ]
        # x = points[0][0][0]
        # y = points[0][0][1]
        # TODO: should we takes points from previous iteration
        #  or look for new each time ?
        points: Optional[np.ndarray] = cv2.goodFeaturesToTrack(
            previous_frame.image_gray,
            maxCorners=self.max_corners,
            qualityLevel=self.quality_level,
            minDistance=self.min_distance,
            blockSize=self.block_size,
        )

        if points is None:
            logger.debug(
                "Lucas-Kanade: no tracking points found on frame %s",
                previous_frame.index,
            )
            return None

        logger.debug(
            "Lucas-Kanade: found %s tracking points on frame %s",
            len(points),
            previous_frame.index,
        )

        # cv2 expects 2D array of points for nextPts parameter,
        # so we need to create an empty array with the same shape as points
        # just to avoid type errors/warnings
        initial_next_points = np.empty_like(points)

        # next_points - tracking points in the current frame
        # status - status of each tracking point (0 - lost, 1 - found)
        next_points, status, error = cv2.calcOpticalFlowPyrLK(
            previous_frame.image_gray,
            current_frame.image_gray,
            points,
            initial_next_points,
            **self._lk_params
        )

        if next_points is None or status is None:
            # Cant track displacement between frames
            return None

        # get only valid points with status == 1
        valid_previous_points = points[status.flatten() == 1]
        valid_current_points = next_points[status.flatten() == 1]

        detected_points_count = len(points)
        tracked_points_count = len(valid_previous_points)

        tracking_success_rate = tracked_points_count / detected_points_count

        if tracking_success_rate < self.min_tracking_success_rate:
            # Not enough trackable points
            # consider this as a failure
            return None

        # RANSAC rejects bad points (cars, water, etc.)
        # allows tracking displacement and rotation
        # inlier -> normal point that corresponds to the main movement
        # outlier -> bad point that should be discarded
        affine_matrix, inliers = cv2.estimateAffinePartial2D(
            valid_previous_points,
            valid_current_points,
            method=cv2.RANSAC,
            ransacReprojThreshold=self.ransac_reprojection_threshold,
            maxIters=500,
            confidence=0.95,
            refineIters=5,
        )
        """
        affine_matrix format:
        affine_matrix = np.array([
            [a, -b, tx],
            [b,  a, ty],
        ])
        a and b describes rotation and scale
        
        [a, -b, tx]:
        a - how much does the old X affect the new X
        -b - how much does the old Y affect the new X
        tx — displacement X
        
        [b,  a, ty]:
        ty — displacement Y
        b - how much does the old X affect the new Y
        a - how much does the old Y affect the new Y
        
        Examples:
            No scale, no rotation, only displacement:
            [
                [1, 0, 10],
                [0, 1, 5],
            ]
            Small rotation:
            [
                [1, -0.05, 12],
                [0.05, 1, -4],
            ]
        
        """

        if affine_matrix is None or inliers is None:
            return None

        inliers_count = int(inliers.sum())
        if inliers_count < self.min_affine_inliers:
            logger.debug(
                "Lucas-Kanade: only %s affine inliers between frames %s and %s",
                inliers_count,
                previous_frame.index,
                current_frame.index,
            )
            return None

        inlier_ratio = inliers_count / tracked_points_count
        if inlier_ratio < self.min_affine_inlier_ratio:
            logger.debug(
                "Lucas-Kanade: low affine inlier ratio %.2f between frames %s and %s "
                "(%s/%s inliers)",
                inlier_ratio,
                previous_frame.index,
                current_frame.index,
                inliers_count,
                tracked_points_count,
            )
            return None

        """
        inliers - array of inlier points indexes, describes point is good or not: 1 - inlier (good), 0 - outlier
        format:
        [
            [1],
            [0],
            [1],
            [1],
            [0],
        ]
        """
        # get flat array and cast to bool
        inlier_mask = inliers.ravel().astype(bool)
        # boolean indexing to get only inlier points and reshape to 2D array (N, 1, 2) -> (N, 2)
        previous_inlier_points = valid_previous_points[inlier_mask].reshape(-1, 2)
        current_inlier_points = valid_current_points[inlier_mask].reshape(-1, 2)

        # Translation stored in an affine matrix is defined at image origin (top-left corner)
        # Measuring the transformed frame center avoids treating rotation
        # around the center as additional translation.
        frame_height, frame_width = previous_frame.image_gray.shape
        # create frame center in format [x, y, 1], to fit the affine matrix format
        frame_center = np.array(
            [frame_width / 2.0, frame_height / 2.0, 1.0],
            dtype=np.float64,
        )
        # perform matrix multiplication to get the center of the transformed frame
        # (x, y) = affine_matrix @ (x, y, 1)
        # x = a * x + -b * y + tx
        # y = b * x + a * y + ty
        transformed_center = affine_matrix @ frame_center
        # get displacement from the center in pixels
        dx_pixels = float(transformed_center[0] - frame_center[0])
        dy_pixels = float(transformed_center[1] - frame_center[1])

        # rotation_radians = math.atan2(b, a)
        # positive means clockwise rotation
        rotation_radians = math.atan2(
            float(affine_matrix[1, 0]),
            float(affine_matrix[0, 0]),
        )

        logger.debug(
            "Lucas-Kanade: tracked %s/%s points (%.2f%%), %s affine inliers "
            "between frames %s and %s\n"
            "Center displacement: (%.2f, %.2f), rotation: %.3f degrees",
            tracked_points_count,
            detected_points_count,
            tracking_success_rate * 100,
            inliers_count,
            previous_frame.index,
            current_frame.index,
            dx_pixels,
            dy_pixels,
            math.degrees(rotation_radians),
        )

        return OpticalFlowResult(
            dx_pixels=dx_pixels,
            dy_pixels=dy_pixels,
            rotation_radians=rotation_radians,
            previous_inlier_points=previous_inlier_points,
            current_inlier_points=current_inlier_points,
        )
