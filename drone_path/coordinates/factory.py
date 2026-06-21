from drone_path.coordinates.providers import (
    CoordinateProvider,
    MetadataCoordinateProvider,
    SubtitleCoordinateProvider,
)


def create_default_coordinate_providers() -> list[CoordinateProvider]:
    return [
        MetadataCoordinateProvider(),
        SubtitleCoordinateProvider(),
    ]
