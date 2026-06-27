import re
import subprocess
from pathlib import Path

from drone_path.coordinates import is_coordinates_valid
from drone_path.coordinates import TimedCoordinates, Coordinates
from drone_path.reference_trajectory.source_base import ReferenceTrajectorySource

"""
Example SRT content:
00:00:05,000 --> 00:00:08,000
This is the first subtitle line.

00:00:08,500 --> 00:00:12,000
And this is the second subtitle
that spans two lines.
"""
SRT_TIME_PATTERN = re.compile(
    r"(?P<start>\d{2}:\d{2}:\d{2},\d{3})\s+-->\s+"
    r"(?P<end>\d{2}:\d{2}:\d{2},\d{3})"
)

# support only one format for now
COORDINATES_PATTERN = re.compile(
    r"GPS\s*\(\s*"
    r"(?P<longitude>[+-]?\d+(?:\.\d+)?)\s*,\s*"
    r"(?P<latitude>[+-]?\d+(?:\.\d+)?)\s*,\s*"
    r"(?P<altitude>[+-]?\d+(?:\.\d+)?)"
    r"\s*\)",
    re.IGNORECASE,
)


class EmbeddedSrtReferenceTrajectorySource(ReferenceTrajectorySource):
    def get_reference_trajectory(
            self,
            video_path: Path,
            limit_to_seconds: float | None = None,
    ) -> list[TimedCoordinates]:
        srt_content = self._extract_srt_content(video_path)
        if not srt_content:
            return []
        # try to parse srt content to coordinates
        return self._parse_srt_content(
            srt_content,
            limit_to_seconds=limit_to_seconds,
        )

    def _extract_srt_content(self, video_path: Path) -> str:
        """
        Extract SRT content from the video file.
        """
        # get srt content as string
        result = subprocess.run(
            [
                "ffmpeg",
                "-i",
                str(video_path),
                "-map",
                "0:s:0",
                "-f",
                "srt",
                "-",
            ],
            capture_output=True,
            text=True,
        )

        if result.returncode != 0:
            return ""

        return result.stdout

    def _parse_srt_content(
            self,
            srt_content: str,
            limit_to_seconds: float | None = None,
    ) -> list[TimedCoordinates]:
        """
        Parse SRT content and extract TimedCoordinates.
        """
        blocks = self._split_srt_blocks(srt_content)

        reference_trajectory: list[TimedCoordinates] = []

        for block in blocks:
            timestamp_seconds = self._extract_timestamp_seconds(block)

            if timestamp_seconds is None:
                continue

            if (
                    limit_to_seconds is not None
                    and timestamp_seconds > limit_to_seconds
            ):
                break

            coordinates = self._extract_coordinates(block)

            if coordinates is None:
                continue

            reference_trajectory.append(
                TimedCoordinates(
                    video_time_seconds=timestamp_seconds,
                    coordinates=coordinates,
                )
            )

        return reference_trajectory

    def _split_srt_blocks(self, srt_content: str) -> list[str]:
        """
        Split SRT content into blocks, each block representing a subtitle entry.
        """
        # blocks are separated by two consecutive newlines
        normalized_content = srt_content.replace("\r\n", "\n").replace("\r", "\n")

        return [
            block.strip()
            for block in re.split(r"\n\s*\n", normalized_content)
            if block.strip()
        ]

    def _extract_timestamp_seconds(self, block: str) -> float | None:
        match = SRT_TIME_PATTERN.search(block)

        if match is None:
            return None
        # take start time as coordinate timestamp
        return self._parse_srt_time(match.group("start"))

    def _parse_srt_time(self, value: str) -> float:
        """
        Parse SRT time format (HH:MM:SS,mmm) to seconds.
        """
        hours_part, minutes_part, seconds_part = value.split(":")
        seconds_part, milliseconds_part = seconds_part.split(",")

        hours = int(hours_part)
        minutes = int(minutes_part)
        seconds = int(seconds_part)
        milliseconds = int(milliseconds_part)

        return (
                hours * 3600
                + minutes * 60
                + seconds
                + milliseconds / 1000
        )

    def _extract_coordinates(self, block: str) -> Coordinates | None:
        """
        Extract coordinates from the subtitle text.
        Assumes the subtitle text contains coordinates in the format "lat, lon".
        """
        match = COORDINATES_PATTERN.search(block)

        if match is None:
            return None

        longitude = float(match.group("longitude"))
        latitude = float(match.group("latitude"))

        if not is_coordinates_valid(latitude, longitude):
            return None

        return Coordinates(
            latitude=latitude,
            longitude=longitude,
        )
