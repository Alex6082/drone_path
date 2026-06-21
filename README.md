## How to configure the application:
1. Install `uv` if it is not installed yet:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
 ```
2. Install Python and project dependencies:
```bash
uv sync
```
3. Run the application:
```bash
uv run main.py
```

## How to use the application:
1. Run the application:
```bash
uv run main.py
```

The GPS data from subtitles is not used for prediction - it is used only for validation or to get start point.

The application always processes the video from the first frame, but the geolocation anchor can be set at any known video timestamp.
This allows the trajectory to be corrected relative to a known object or frame, not necessarily relative to the first frame.

## Technology Choices

- **Python 3.12** — chosen because the required computer vision libraries support it well. For example, `opencv-python` provides prebuilt packages for Python 3.12: https://pypi.org/project/opencv-python/