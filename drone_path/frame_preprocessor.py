from dataclasses import dataclass

import cv2
import numpy as np

from drone_path.video import VideoFrame


@dataclass(frozen=True)
class OpticalFlowFrame:
    index: int
    timestamp_seconds: float
    image_gray: np.ndarray


class FramePreprocessor:
    def __init__(self, resize_width: int | None = 640):
        if resize_width is not None and resize_width <= 0:
            raise ValueError("resize_width must be greater than 0 or None.")

        self.resize_width = resize_width

    def process(self, frame: VideoFrame) -> OpticalFlowFrame:
        image_bgr = self._resize_if_needed(frame.image_bgr)
        image_gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)

        return OpticalFlowFrame(
            index=frame.index,
            timestamp_seconds=frame.timestamp_seconds,
            image_gray=image_gray,
        )

    def _resize_if_needed(self, image_bgr: np.ndarray) -> np.ndarray:
        if self.resize_width is None:
            return image_bgr

        current_height, current_width = image_bgr.shape[:2]
        if self.resize_width >= current_width:
            return image_bgr

        scale = self.resize_width / current_width
        target_height = round(current_height * scale)

        return cv2.resize(
            image_bgr,
            (self.resize_width, target_height),
            interpolation=cv2.INTER_AREA,
        )
