import math
import pytest
from drone_path.motion import GroundMotion, LocalTrajectoryPoint, TrajectoryEstimator


def test_trajectory_accumulates_ground_motion() -> None:
    estimator = TrajectoryEstimator()

    estimator.update(GroundMotion(dx_meters=2.0, dy_meters=1.0, rotation_radians=0.0), 0.5)
    estimator.update(GroundMotion(dx_meters=-0.5, dy_meters=3.0, rotation_radians=0.0), 1.0)

    points = estimator.get_points()

    assert points == [
        LocalTrajectoryPoint(0.0, 0.0, 0.0, 0.0),  # initial point added automatically
        LocalTrajectoryPoint(0.5, 2.0, 1.0, 0.0),
        LocalTrajectoryPoint(1.0, 1.5, 4.0, 0.0),
    ]


def test_update_moves_forward_without_rotation() -> None:
    estimator = TrajectoryEstimator()

    point = estimator.update(
        GroundMotion(
            dx_meters=0.0,
            dy_meters=1.0,
            rotation_radians=0.0,
        ),
        timestamp_seconds=1.0,
    )

    assert point.x_meters == pytest.approx(0.0)
    assert point.y_meters == pytest.approx(1.0)
    assert point.heading_radians == pytest.approx(0.0)


def test_update_moves_right_without_rotation() -> None:
    estimator = TrajectoryEstimator()

    point = estimator.update(
        GroundMotion(
            dx_meters=1.0,
            dy_meters=0.0,
            rotation_radians=0.0,
        ),
        timestamp_seconds=1.0,
    )

    assert point.x_meters == pytest.approx(1.0)
    assert point.y_meters == pytest.approx(0.0)
    assert point.heading_radians == pytest.approx(0.0)


def test_positive_rotation_means_clockwise() -> None:
    estimator = TrajectoryEstimator()

    estimator.update(
        GroundMotion(
            dx_meters=0.0,
            dy_meters=0.0,
            rotation_radians=math.radians(90),
        ),
        timestamp_seconds=1.0,
    )

    point = estimator.update(
        GroundMotion(
            dx_meters=0.0,
            dy_meters=1.0,
            rotation_radians=0.0,
        ),
        timestamp_seconds=2.0,
    )

    assert point.x_meters == pytest.approx(1.0)
    assert point.y_meters == pytest.approx(0.0)
    assert point.heading_radians == pytest.approx(math.radians(90))
