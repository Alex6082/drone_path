import pytest

from drone_path.coordinates import ReferencePoint, Coordinates, TimedCoordinates, CoordinateSource
from drone_path.georeferencing import LocalTrajectoryToCoordinatesConverter
from drone_path.motion import LocalTrajectoryPoint


@pytest.fixture
def reference_point() -> ReferencePoint:
    return ReferencePoint(
        point=TimedCoordinates(
            coordinates=Coordinates(
                latitude=48.0,
                longitude=25.0,
            ),
            video_time_seconds=0.0,
        ),
        source=CoordinateSource.MANUAL
    )


def test_convert_reference_local_point_returns_reference_coordinates(
        reference_point: ReferencePoint,
):
    converter = LocalTrajectoryToCoordinatesConverter()

    trajectory = [
        LocalTrajectoryPoint(
            timestamp_seconds=0.0,
            x_meters=0.0,
            y_meters=0.0,
            heading_radians=0.0,
        )
    ]

    result = converter.convert(
        reference_point=reference_point,
        trajectory=trajectory,
    )

    assert result == [
        TimedCoordinates(
            coordinates=Coordinates(
                latitude=48.0,
                longitude=25.0,
            ),
            video_time_seconds=0.0,
        )
    ]


def test_convert_north_offset_increases_latitude(
        reference_point: ReferencePoint,
):
    converter = LocalTrajectoryToCoordinatesConverter()

    trajectory = [
        LocalTrajectoryPoint(
            timestamp_seconds=0.0,
            x_meters=0.0,
            y_meters=0.0,
            heading_radians=0.0,
        ),
        LocalTrajectoryPoint(
            timestamp_seconds=1.0,
            x_meters=0.0,
            y_meters=100.0,
            heading_radians=0.0,
        ),
    ]

    result = converter.convert(
        reference_point=reference_point,
        trajectory=trajectory,
    )

    assert result[1].coordinates.latitude > reference_point.coordinates.latitude
    assert result[1].coordinates.longitude == reference_point.coordinates.longitude
