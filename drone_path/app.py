import logging
import math
from pathlib import Path

from drone_path.config import AppConfig
from drone_path.coordinates import (
    create_default_coordinate_providers,
    ReferencePoint,
    ReferencePointResolver, TimedCoordinates,
)
from drone_path.frame_preprocessor import FramePreprocessor, OpticalFlowFrame
from drone_path.georeferencing import LocalTrajectoryToCoordinatesConverter
from drone_path.motion import (
    GroundMotion,
    MotionEstimator, GroundPlaneProjector,
    TrajectoryEstimator, LocalTrajectoryPoint
)
from drone_path.optical_flow import create_optical_flow_engine, OpticalFlowResult
from drone_path.video import VideoReader, VideoFrame
from drone_path.video_file import validate_video_file
from drone_path.visualization import TrajectoryMapVisualizer
from drone_path.reference_trajectory import create_reference_trajectory_provider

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
        processed_frame_width = min(config.resize_width, video_reader.width)
        processed_frame_height = round(
            processed_frame_width * video_reader.height / video_reader.width
        )
        ground_plane_projector = GroundPlaneProjector(
            frame_width_pixels=processed_frame_width,
            frame_height_pixels=processed_frame_height,
            altitude_meters=config.initial_altitude_meters,
            horizontal_fov_degrees=config.horizontal_fov_degrees,
            camera_pitch_degrees=config.camera_pitch_degrees,
        )
        motion_estimator = MotionEstimator(ground_plane_projector)
        trajectory_estimator = TrajectoryEstimator(
            initial_heading_radians=math.radians(config.initial_yaw_degrees)
        )

        last_logged_percent = -1
        duration_seconds = video_reader.duration_seconds

        previous_frame: OpticalFlowFrame | None = None

        for video_frame in video_reader.iter_frames():
            video_frame: VideoFrame
            # preprocess frame for Optical Flow: make gray and resize
            frame: OpticalFlowFrame = preprocessor.process(video_frame)

            progress_percent = int(frame.timestamp_seconds / duration_seconds * 100)
            progress_percent = min(progress_percent, 100)

            # log progress every 10%
            current_progress_bucket = progress_percent // 10 * 10
            if current_progress_bucket != last_logged_percent:
                logger.info("Processing video: %s%%", current_progress_bucket)
                last_logged_percent = current_progress_bucket

            if previous_frame is None:
                previous_frame = frame
                continue

            # displacement between frames in pixels
            optical_flow_result: OpticalFlowResult | None = optical_flow.calculate(previous_frame, frame)
            # save the current frame for the next iteration
            previous_frame = frame

            if optical_flow_result is None:
                continue

            ground_motion: GroundMotion | None = motion_estimator.update(
                optical_flow_result
            )
            if ground_motion is None:
                continue

            trajectory_estimator.update(
                ground_motion=ground_motion,
                timestamp_seconds=frame.timestamp_seconds
            )
    logger.info("Processing video: 100%")

    trajectory: list[LocalTrajectoryPoint] = trajectory_estimator.get_points()
    logger.info("Trajectory estimation completed: %s points", len(trajectory))

    coordinates_converter = LocalTrajectoryToCoordinatesConverter()

    trajectory_coordinates: list[TimedCoordinates] = coordinates_converter.convert(
        reference_point=reference_point,
        trajectory=trajectory,
    )

    visualizer = TrajectoryMapVisualizer()

    reference_trajectory: list[TimedCoordinates] | None = None
    if config.include_reference_trajectory:
        logger.info("Loading reference trajectory...")
        reference_trajectory_provider = create_reference_trajectory_provider()
        reference_trajectory = reference_trajectory_provider.get_reference_trajectory(
            video_path,
            limit_to_seconds=config.limit_to_seconds,
        )
        if reference_trajectory:
            logger.info("Reference trajectory loaded: %s points", len(reference_trajectory))
        else:
            logger.warning("No reference trajectory found for the video.")

    result_path = visualizer.visualize(
        trajectory_coordinates,
        reference_trajectory,
    )

    logger.info(f"Done! Result saved to: {result_path}")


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
