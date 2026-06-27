from pathlib import Path

import folium

from drone_path.coordinates import TimedCoordinates

OUTPUT_DIR = "outputs"


class TrajectoryMapVisualizer:
    def visualize(
        self,
        trajectory: list[TimedCoordinates],
        reference_trajectory: list[TimedCoordinates] | None = None,
        output_name: str = "trajectory_map",
    ) -> str:
        if not trajectory:
            raise ValueError("Cannot visualize empty trajectory")

        trajectory_points = [
            (
                point.coordinates.latitude,
                point.coordinates.longitude,
            )
            for point in trajectory
        ]

        start_point = trajectory_points[0]
        finish_point = trajectory_points[-1]

        map_ = folium.Map(
            location=start_point,
            zoom_start=18,
        )

        folium.PolyLine(
            locations=trajectory_points,
            weight=4,
            opacity=0.8,
            tooltip="Estimated trajectory",
        ).add_to(map_)

        folium.Marker(
            location=start_point,
            tooltip="Start",
            popup="Start",
            icon=folium.Icon(color="green", icon="play"),
        ).add_to(map_)

        folium.Marker(
            location=finish_point,
            tooltip="Finish",
            popup="Finish",
            icon=folium.Icon(color="red", icon="flag"),
        ).add_to(map_)

        output_path = Path(f"{OUTPUT_DIR}/{output_name}.html")
        output_path.parent.mkdir(parents=True, exist_ok=True)

        file_index = 0
        while output_path.exists():
            file_index += 1
            output_path = Path(f"{OUTPUT_DIR}/{output_name}_{file_index}.html")

        map_.save(output_path)

        return str(output_path)
