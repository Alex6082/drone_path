# Local trajectory -> GPS coordinates trajectory
import math
from bisect import bisect_left

from drone_path.coordinates import ReferencePoint, TimedCoordinates, Coordinates
from drone_path.motion import LocalTrajectoryPoint

EARTH_RADIUS_METERS = 6_371_000
# Approximation: one latitude degree is Earth circumference divided by 360.
METERS_PER_DEGREE_LATITUDE = 2 * math.pi * EARTH_RADIUS_METERS / 360


class LocalTrajectoryToCoordinatesConverter:
    def convert(
            self,
            reference_point: ReferencePoint,
            trajectory: list[LocalTrajectoryPoint],
    ) -> list[TimedCoordinates]:
        if not trajectory:
            return []

        # One degree of longitude becomes shorter away from the equator,
        # because longitude lines converge toward the poles
        # Therefore longitude scale depends on the reference latitude
        meters_per_degree_longitude = (
                METERS_PER_DEGREE_LATITUDE
                * math.cos(math.radians(reference_point.coordinates.latitude))
        )

        coordinates: list[TimedCoordinates] = []

        reference_local_point = self._find_nearest_point(
            trajectory=trajectory,
            timestamp_seconds=reference_point.video_time_seconds,
        )
        # Use the local trajectory point that corresponds to the GPS reference point
        # as the origin for relative offsets.
        # The point offset from itself is zero:
        #   point.x_meters - reference_local_point.x_meters = 0
        #   point.y_meters - reference_local_point.y_meters = 0
        for point in trajectory:
            east_offset_meters = point.x_meters - reference_local_point.x_meters
            north_offset_meters = point.y_meters - reference_local_point.y_meters

            latitude = reference_point.coordinates.latitude + (
                    north_offset_meters / METERS_PER_DEGREE_LATITUDE
            )
            longitude = reference_point.coordinates.longitude + (
                    east_offset_meters / meters_per_degree_longitude
            )

            coordinates.append(TimedCoordinates(
                coordinates=Coordinates(
                    latitude=latitude,
                    longitude=longitude
                ),
                video_time_seconds=point.timestamp_seconds
            ))

        return coordinates

    def _find_nearest_point(
            self,
            trajectory: list[LocalTrajectoryPoint],
            timestamp_seconds: float,
    ) -> LocalTrajectoryPoint:
        """
        Find the trajectory point closest in time to the given timestamp.

        Assumes trajectory is sorted by timestamp_seconds.
        """
        timestamps = [point.timestamp_seconds for point in trajectory]
        index = bisect_left(timestamps, timestamp_seconds)

        if index == 0:
            return trajectory[0]
        if index == len(trajectory):
            return trajectory[-1]

        # If the timestamp is between two points, return the one closest in time.
        left_point = trajectory[index - 1]
        right_point = trajectory[index]

        left_diff = abs(left_point.timestamp_seconds - timestamp_seconds)
        right_diff = abs(right_point.timestamp_seconds - timestamp_seconds)

        if left_diff <= right_diff:
            return left_point

        return right_point
