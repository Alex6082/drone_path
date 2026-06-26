from drone_path.motion import GroundMotion, LocalTrajectoryPoint, TrajectoryEstimator


def test_trajectory_accumulates_ground_motion() -> None:
    estimator = TrajectoryEstimator()

    estimator.update(GroundMotion(dx_meters=2.0, dy_meters=1.0), 0.5)
    estimator.update(GroundMotion(dx_meters=-0.5, dy_meters=3.0), 1.0)

    points = estimator.get_points()

    assert points == [
        LocalTrajectoryPoint(0.0, 0.0, 0.0), # initial point added automatically
        LocalTrajectoryPoint(0.5, 2.0, 1.0),
        LocalTrajectoryPoint(1.0, 1.5, 4.0),
    ]
