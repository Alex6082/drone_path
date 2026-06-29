import argparse
import logging
from pathlib import Path

from drone_path.app import run
from drone_path.config import AppConfig
from drone_path.coordinates import CoordinateSource, Coordinates, ReferencePoint
from drone_path.coordinates import TimedCoordinates
from drone_path.helpers.timestamp import parse_timestamp

logger = logging.getLogger(__name__)


def run_cli() -> None:
    """
    Entry point for the command-line interface (CLI) of the application.
    """
    parser = _create_parser()
    args = parser.parse_args()

    try:
        config = _build_config(args)
    except ValueError as error:
        parser.error(str(error))

    _setup_logging(config.log_level)

    try:
        run(config)
    except (FileNotFoundError, ValueError) as error:
        logger.error("%s", error)
        raise SystemExit(1) from error


def _create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Predict a drone flight path from a video file."
    )
    parser.add_argument(
        "--video",
        required=True,
        type=Path,
        help="Path to the source video file.",
    )
    parser.add_argument(
        "--ref-lat",
        type=float,
        help="Manual reference point latitude in decimal degrees.",
    )
    parser.add_argument(
        "--ref-lon",
        type=float,
        help="Manual reference point longitude in decimal degrees.",
    )
    parser.add_argument(
        "--ref-time",
        help="Manual reference point video time: HH:MM:SS, MM:SS, or seconds.",
    )
    parser.add_argument(
        "--frame-step",
        type=int,
        default=2,
        help="Read every Nth video frame.",
    )
    parser.add_argument(
        "--resize-width",
        type=int,
        default=640,
        help="Resize frames to this width before preprocessing.",
    )
    parser.add_argument(
        "--limit-to-seconds",
        type=float,
        help="Process video frames only up to this timestamp in seconds.",
    )
    parser.add_argument(
        "--initial-altitude-meters",
        type=float,
        default=AppConfig.initial_altitude_meters,
        help="Initial drone altitude above ground in meters.",
    )
    parser.add_argument(
        "--initial-yaw-degrees",
        type=float,
        default=AppConfig.initial_yaw_degrees,
        help="Initial drone yaw in degrees relative to the local X axis.",
    )
    parser.add_argument(
        "--horizontal-fov-degrees",
        type=float,
        default=AppConfig.horizontal_fov_degrees,
        help="Camera horizontal field of view in degrees.",
    )
    parser.add_argument(
        "--camera-pitch-degrees",
        type=float,
        default=AppConfig.camera_pitch_degrees,
        help=(
            "Fixed camera pitch in DJI degrees: 0 is horizontal and "
            "-90 is straight down."
        ),
    )
    parser.add_argument(
        "--reference-trajectory",
        type=int,
        choices=(0, 1),
        default=1,
        help="Add the reference trajectory to the map (1 or 0).",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"),
        help="Logging verbosity.",
    )

    return parser


def _build_config(args: argparse.Namespace) -> AppConfig:
    return AppConfig(
        video_path=args.video,
        reference_point=_build_manual_reference_point(args),
        frame_step=args.frame_step,
        resize_width=args.resize_width,
        limit_to_seconds=args.limit_to_seconds,
        initial_altitude_meters=args.initial_altitude_meters,
        initial_yaw_degrees=args.initial_yaw_degrees,
        horizontal_fov_degrees=args.horizontal_fov_degrees,
        camera_pitch_degrees=args.camera_pitch_degrees,
        include_reference_trajectory=bool(args.reference_trajectory),
        log_level=args.log_level,
    )


def _build_manual_reference_point(args: argparse.Namespace) -> ReferencePoint | None:
    has_latitude = args.ref_lat is not None
    has_longitude = args.ref_lon is not None

    if has_latitude != has_longitude:
        raise ValueError("--ref-lat and --ref-lon must be provided together.")

    if not has_latitude:
        if args.ref_time is not None:
            raise ValueError("--ref-time requires --ref-lat and --ref-lon.")
        return None

    latitude = args.ref_lat
    longitude = args.ref_lon

    if not -90 <= latitude <= 90:
        raise ValueError("--ref-lat must be between -90 and 90.")

    if not -180 <= longitude <= 180:
        raise ValueError("--ref-lon must be between -180 and 180.")

    try:
        video_time_seconds = parse_timestamp(args.ref_time or "0")
    except ValueError as error:
        raise ValueError(
            "--ref-time must use HH:MM:SS, MM:SS, or seconds format."
        ) from error

    return ReferencePoint(
        point=TimedCoordinates(
            coordinates=Coordinates(
                latitude=latitude,
                longitude=longitude,
            ),
            video_time_seconds=video_time_seconds,
        ),
        source=CoordinateSource.MANUAL,
    )


def _setup_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )
