from pathlib import Path

import folium

from drone_path.coordinates import TimedCoordinates

OUTPUT_DIR = "outputs"


class TrajectoryMapVisualizer:
    """
    visualize trajectory on a map
    optional: visualize reference trajectory to compare with estimated trajectory
    """

    def visualize(
            self,
            trajectory: list[TimedCoordinates],
            reference_trajectory: list[TimedCoordinates] | None = None,
            output_name: str = "trajectory_map",
    ) -> str:
        if not trajectory:
            raise ValueError("Cannot visualize empty trajectory")

        estimated_points = self._trajectory_to_map_points(trajectory)

        map_ = folium.Map(
            location=estimated_points[0], # initial center
            zoom_start=18,
        )

        self._add_trajectory_layer(
            map_,
            estimated_points,
            "Estimated trajectory",
            "yellow",
            "green",
            "red",
        )

        if reference_trajectory:
            reference_points = self._trajectory_to_map_points(reference_trajectory)
            self._add_trajectory_layer(
                map_,
                reference_points,
                "Reference trajectory",
                "blue",
                "green",
                "red",
            )

        output_path = Path(f"{OUTPUT_DIR}/{output_name}.html")
        output_path.parent.mkdir(parents=True, exist_ok=True)

        file_index = 0
        while output_path.exists():
            file_index += 1
            output_path = Path(f"{OUTPUT_DIR}/{output_name}_{file_index}.html")

        map_.save(output_path)

        return str(output_path)

    def _trajectory_to_map_points(
            self,
            trajectory: list[TimedCoordinates],
    ) -> list[tuple[float, float]]:
        """
        Convert local trajectory to list of (latitude, longitude) points
        """
        return [
            (
                point.coordinates.latitude,
                point.coordinates.longitude,
            )
            for point in trajectory
        ]

    def _add_trajectory_layer(
            self,
            map_: folium.Map,
            points: list[tuple[float, float]],
            name: str,
            line_color: str,
            start_marker_color: str,
            finish_marker_color: str,
    ) -> None:
        if not points:
            return

        start_point = points[0]
        finish_point = points[-1]

        folium.PolyLine(
            locations=points,
            weight=4,
            opacity=0.8,
            tooltip=name,
            color=line_color,
        ).add_to(map_)

        folium.Marker(
            location=start_point,
            tooltip=f"{name} start",
            popup=f"{name} start",
            icon=folium.Icon(color=start_marker_color, icon="play"),
        ).add_to(map_)

        folium.Marker(
            location=finish_point,
            tooltip=f"{name} finish",
            popup=f"{name} finish",
            icon=folium.Icon(color=finish_marker_color, icon="flag"),
        ).add_to(map_)
