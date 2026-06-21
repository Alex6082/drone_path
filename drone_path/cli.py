from drone_path.coordinates import (
    create_default_coordinate_providers,
    ReferencePointResolver,
    ReferencePoint,
    CoordinateSource,
    Coordinates,
    TimedCoordinates,
)
from drone_path.helpers.timestamp import parse_timestamp
from drone_path.video_file import validate_video_file


def run_cli() -> None:
    """
    Entry point for the command-line interface (CLI) of the application
    """
    while True:
        print()
        print("1. Select video file")
        print("2. Exit")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            handle_video_selection()
            break
        elif choice == "2":
            break
        else:
            print("Invalid option. Please try again.")
            continue

    print("bye bye")


def handle_video_selection() -> None:
    """
    Handle the video file selection and reference point retrieval process
    """
    file_path = input("Enter video file path: ").strip()

    try:
        video_path = validate_video_file(file_path)
    except (FileNotFoundError, ValueError) as error:
        print(f"Invalid video file: {error}")
        return

    coordinate_providers = create_default_coordinate_providers()

    resolved_reference_points = ReferencePointResolver(
        coordinate_providers
    ).resolve(video_path)

    selected_coordinates = choose_reference_point(resolved_reference_points)

    print()
    print("Selected reference point:")
    print(f"Video time (seconds): {selected_coordinates.video_time_seconds}")
    print(f"Latitude: {selected_coordinates.coordinates.latitude}")
    print(f"Longitude: {selected_coordinates.coordinates.longitude}")
    print(f"Source: {selected_coordinates.source.value}")


def choose_reference_point(
        resolved_reference_points: list[ReferencePoint],
) -> ReferencePoint:
    """
    Prompt the user to choose a resolved reference point or enter one manually.
    """
    print()
    print("Select reference point source:")

    menu_items: list[ReferencePoint | CoordinateSource] = []

    for resolved_reference_point in resolved_reference_points:
        menu_items.append(resolved_reference_point)
        label = (
            f"{resolved_reference_point.source.value} "
            f"({resolved_reference_point.coordinates.latitude}, "
            f"{resolved_reference_point.coordinates.longitude})"
        )
        print(f"{len(menu_items)}. {label}")

    menu_items.append(CoordinateSource.MANUAL)
    print(f"{len(menu_items)}. Manual input")

    while True:
        choice = input("Choose an option: ").strip()

        if not choice.isdigit():
            print("Invalid option. Please enter a number.")
            continue

        index = int(choice) - 1

        if index < 0 or index >= len(menu_items):
            print("Invalid option. Please try again.")
            continue

        selected = menu_items[index]

        if selected == CoordinateSource.MANUAL:
            return read_manual_reference_point()

        if isinstance(selected, ReferencePoint):
            return selected

        raise ValueError(f"Unsupported reference point menu item: {selected}")


def read_manual_reference_point() -> ReferencePoint:
    coordinates = read_coordinates()
    video_time_seconds = read_video_time()

    return ReferencePoint(
        point=TimedCoordinates(
            coordinates=coordinates,
            video_time_seconds=video_time_seconds,
        ),
        source = CoordinateSource.MANUAL,
    )

def read_coordinates() -> Coordinates:
    while True:
        print("Enter coordinates in Decimal Degrees format (e.g., 48.2658, 25.9185):")
        raw_latitude = input("Enter latitude: ").strip()
        raw_longitude = input("Enter longitude: ").strip()

        try:
            latitude = float(raw_latitude)
            longitude = float(raw_longitude)
        except ValueError:
            print("Coordinates must be valid numbers. try again")
            continue

        if not -90 <= latitude <= 90:
            print("Latitude must be between -90 and 90.")
            continue

        if not -180 <= longitude <= 180:
            print("Longitude must be between -180 and 180.")
            continue

        return Coordinates(
            latitude=latitude,
            longitude=longitude,
        )

def read_video_time() -> float:
    while True:
        raw_video_time = input("Enter video time [HH:MM:SS, MM:SS, or seconds] or press Enter for 0: ").strip()
        try:
            return parse_timestamp(raw_video_time) if raw_video_time else 0.0
        except ValueError:
            print(f"Invalid time format for {raw_video_time}. Please try again.")
            continue
