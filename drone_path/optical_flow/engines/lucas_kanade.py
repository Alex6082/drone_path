import logging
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
        """
        self.max_corners = max_corners
        self.quality_level = quality_level
        self.min_distance = min_distance
        self.block_size = block_size
        self.min_tracking_success_rate = min_tracking_success_rate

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

        # get each point's displacement
        displacements = valid_current_points - valid_previous_points

        # calculate median displacement in pixels for each direction
        dx_pixels = float(np.median(displacements[:, 0, 0]))
        dy_pixels = float(np.median(displacements[:, 0, 1]))

        logger.debug(
            "Lucas-Kanade: tracked %s/%s points (%.2f%%) between frames %s and %s\nDisplacement: (%.2f, %.2f)",
            tracked_points_count,
            detected_points_count,
            tracking_success_rate * 100,
            previous_frame.index,
            current_frame.index,
            dx_pixels,
            dy_pixels
        )

        return OpticalFlowResult(
            dx_pixels=dx_pixels, # displacement right
            dy_pixels=dy_pixels # displacement down
        )
