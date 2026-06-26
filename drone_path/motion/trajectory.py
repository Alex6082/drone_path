from drone_path.motion.models import LocalTrajectoryPoint, GroundMotion


class TrajectoryEstimator:
    def __init__(self) -> None:
        self._x_meters: float = 0.0
        self._y_meters: float = 0.0

        self._points: list[LocalTrajectoryPoint] = [
            LocalTrajectoryPoint(
                timestamp_seconds=0.0,
                x_meters=self._x_meters,
                y_meters=self._y_meters,
            )
        ]

    def update(
            self,
            ground_motion: GroundMotion,
            timestamp_seconds: float,
    ) -> LocalTrajectoryPoint:
        self._x_meters += ground_motion.dx_meters
        self._y_meters += ground_motion.dy_meters

        point = LocalTrajectoryPoint(
            timestamp_seconds=timestamp_seconds,
            x_meters=self._x_meters,
            y_meters=self._y_meters,
        )
        self._points.append(point)
        return point

    def get_points(self) -> list[LocalTrajectoryPoint]:
        """
        Returns copy of current trajectory.
        :return:
        """
        return list(self._points)
