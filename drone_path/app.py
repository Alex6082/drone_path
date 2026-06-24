import logging
from pathlib import Path

from drone_path.config import AppConfig
from drone_path.coordinates import (
    create_default_coordinate_providers,
    ReferencePoint,
    ReferencePointResolver,
)
from drone_path.frame_preprocessor import FramePreprocessor, OpticalFlowFrame
from drone_path.optical_flow.factory import create_optical_flow_engine
from drone_path.video import VideoReader, VideoFrame
from drone_path.video_file import validate_video_file

logger = logging.getLogger(__name__)


def run(config: AppConfig) -> None:
    """
    Execute the drone path prediction application workflow.
    """
    video_path = validate_video_file(config.video_path)
    reference_point = config.reference_point or _resolve_reference_point(video_path)

    with VideoReader(
        config.video_path,
        frame_step=config.frame_step,
        limit_to_seconds=config.limit_to_seconds,
    ) as video_reader:
        if reference_point.video_time_seconds > video_reader.duration_seconds:
            raise ValueError(
                f"Reference point video time ({reference_point.video_time_seconds}) "
                f"is after the video duration ({video_reader.duration_seconds})."
            )

        logger.info("Selected reference point")
        logger.info(" - Video time (seconds): %s", reference_point.video_time_seconds)
        logger.info(" - Latitude: %s", reference_point.coordinates.latitude)
        logger.info(" - Longitude: %s", reference_point.coordinates.longitude)
        logger.info(" - Source: %s", reference_point.source.value)

        preprocessor = FramePreprocessor(resize_width=config.resize_width)
        optical_flow = create_optical_flow_engine()

        last_logged_seconds = -1
        duration_seconds = video_reader.duration_seconds

        previous_frame: OpticalFlowFrame | None = None

        for video_frame in video_reader.iter_frames():
            video_frame: VideoFrame
            # preprocess frame for Optical Flow: make gray and resize
            frame: OpticalFlowFrame = preprocessor.process(video_frame)

            current_second = int(frame.timestamp_seconds)
            if current_second != last_logged_seconds:
                logger.debug("Processing second: %s / %s", current_second, duration_seconds)
                last_logged_seconds = current_second

            if previous_frame is None:
                previous_frame = frame
                continue

            optical_flow.calculate(previous_frame, frame)

            previous_frame = frame

def _resolve_reference_point(video_path: Path) -> ReferencePoint:
    coordinate_providers = create_default_coordinate_providers()
    resolved_reference_points = ReferencePointResolver(coordinate_providers).resolve(
        video_path
    )

    if not resolved_reference_points:
        raise ValueError(
            "Could not resolve a reference point from the video. "
            "Provide --ref-lat and --ref-lon manually."
        )

    return resolved_reference_points[0]
