from drone_path.coordinates.providers import (
    StartCoordinateProvider,
    MetadataStartCoordinateProvider,
    SubtitleStartCoordinateProvider,
)


def create_default_start_coordinate_providers() -> list[StartCoordinateProvider]:
    return [
        MetadataStartCoordinateProvider(),
        SubtitleStartCoordinateProvider(),
    ]
