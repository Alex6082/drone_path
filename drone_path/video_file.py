from pathlib import Path

ALLOWED_VIDEO_EXTENSIONS = {".mp4"}


def validate_video_file(file_path: str | Path) -> Path:
    """
    Validate the file path for a video file to ensure it meets specific criteria.
    Can be extended to support more video formats in the future.
    """
    path = Path(file_path).expanduser().resolve()

    if not path.exists():
        raise FileNotFoundError(f"File does not exist: {path}")

    if not path.is_file():
        raise ValueError(f"Path is not a file: {path}")

    if path.suffix.lower() not in ALLOWED_VIDEO_EXTENSIONS:
        raise ValueError(
            f"Unsupported video format: {path.suffix}. "
            f"Allowed formats: {', '.join(sorted(ALLOWED_VIDEO_EXTENSIONS))}"
        )

    return path
