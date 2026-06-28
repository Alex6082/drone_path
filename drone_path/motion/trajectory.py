import math

from drone_path.motion.models import LocalTrajectoryPoint, GroundMotion


class TrajectoryEstimator:
    def __init__(self, initial_heading_radians: float = 0.0) -> None:
        self._x_meters: float = 0.0
        self._y_meters: float = 0.0
        self._heading_radians: float = initial_heading_radians

        self._points: list[LocalTrajectoryPoint] = [
            LocalTrajectoryPoint(
                timestamp_seconds=0.0,
                x_meters=self._x_meters,
                y_meters=self._y_meters,
                heading_radians=self._heading_radians,
            )
        ]

    def update(
            self,
            ground_motion: GroundMotion,
            timestamp_seconds: float,
    ) -> LocalTrajectoryPoint:
        # cos(0) = 1, sin(0) = 0
        heading_cos = math.cos(self._heading_radians)
        heading_sin = math.sin(self._heading_radians)

        # Convert motion from current drone-local coordinates
        # to initial-local trajectory coordinates.
        #
        # Coordinate convention:
        #   x_meters: right from initial heading
        #   y_meters: forward from initial heading
        #   heading_radians: positive means clockwise rotation
        self._x_meters += ground_motion.dx_meters * heading_cos + ground_motion.dy_meters * heading_sin
        self._y_meters += ground_motion.dy_meters * heading_cos - ground_motion.dx_meters * heading_sin

        self._heading_radians += ground_motion.rotation_radians

        point = LocalTrajectoryPoint(
            timestamp_seconds=timestamp_seconds,
            x_meters=self._x_meters,
            y_meters=self._y_meters,
            heading_radians=self._heading_radians,
        )
        self._points.append(point)
        return point

    def get_points(self) -> list[LocalTrajectoryPoint]:
        """
        Returns copy of current trajectory.
        :return:
        """
        return list(self._points)
