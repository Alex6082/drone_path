from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

import cv2
import numpy as np


@dataclass
class VideoFrame:
    index: int
    timestamp_seconds: float
    image_bgr: np.ndarray


class VideoReader:
    """
    Handles reading and processing video files.

    Example usage:
    with VideoReader(path) as reader:
        ...
    """
    def __init__(
            self,
            path: Path,
            frame_step: int = 2  # optimization: read every Nth frame instead of all frames
    ):
        self.path = path
        self.capture = cv2.VideoCapture(str(path))

        if not self.capture.isOpened():
            raise ValueError(f"Could not open video file: {self.path}")

        # frames per second
        self.fps = self.capture.get(cv2.CAP_PROP_FPS)
        self.width = int(self.capture.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.frame_count = int(self.capture.get(cv2.CAP_PROP_FRAME_COUNT))
        self.frame_step = frame_step

    def close(self) -> None:
        if self.capture is not None:
            self.capture.release()

    def __enter__(self) -> "VideoReader":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    @property
    def duration_seconds(self) -> float:
        return self.frame_count / self.fps if self.fps > 0 else 0

    def iter_frames(self) -> Iterator[VideoFrame]:
        """
        Generator that yields frames from the video as numpy arrays.
        """
        frame_index = 0
        while True:
            # cv reads frames in BGR format
            success, cv_frame = self.capture.read()
            if not success:
                # no more frames
                break
            if frame_index % self.frame_step == 0:
                # return only each frame_step frame
                timestamp_seconds = frame_index / self.fps
                yield VideoFrame(
                    index=frame_index,
                    timestamp_seconds=timestamp_seconds,
                    image_bgr=cv_frame
                )
            frame_index += 1
