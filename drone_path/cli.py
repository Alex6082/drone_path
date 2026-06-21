from drone_path.coordinates import create_default_start_coordinate_providers, StartCoordinateDiscoveryService, \
    StartCoordinates, CoordinateSource, Coordinates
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
        elif choice == "2":
            print("Goodbye.")
            return
        else:
            print("Invalid option. Please try again.")


def handle_video_selection() -> None:
    """
    Handle the video file selection and start coordinate retrieval process
    """
    file_path = input("Enter video file path: ").strip()

    try:
        video_path = validate_video_file(file_path)
    except (FileNotFoundError, ValueError) as error:
        print(f"Invalid video file: {error}")
        return

    start_coordinate_providers = create_default_start_coordinate_providers()

    available_coordinates: list[StartCoordinates] = StartCoordinateDiscoveryService(
        start_coordinate_providers
    ).discover(video_path)

    selected_coordinates = choose_initial_coordinates(available_coordinates)

    print()
    print("Selected initial coordinates:")
    print(f"Latitude: {selected_coordinates.coordinates.latitude}")
    print(f"Longitude: {selected_coordinates.coordinates.longitude}")
    print(f"Source: {selected_coordinates.source.value}")


def choose_initial_coordinates(
    available_coordinates: list[StartCoordinates],
) -> StartCoordinates:
    """
    Prompt the user to choose initial coordinates from available sources or enter them manually
    """
    print()
    print("Select initial coordinates source:")

    menu_items: list[StartCoordinates] = []

    for i, result in enumerate(available_coordinates, start=1):
        menu_items.append(result)
        print(f"{i}. {result.source.value}")

    menu_items.append(StartCoordinates(source=CoordinateSource.MANUAL))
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

        if selected.source == CoordinateSource.MANUAL:
            return read_manual_coordinates()

        return selected


def read_manual_coordinates() -> StartCoordinates:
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

        return StartCoordinates(
            source=CoordinateSource.MANUAL,
            coordinates=Coordinates(
                latitude=latitude,
                longitude=longitude,
            )
        )
