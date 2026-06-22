## How to configure the application:
1. Install dependencies:
- `uv` if it is not installed yet
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
 ```
- `libimage-exiftool-perl` if it is not installed yet
```bash
sudo apt install libimage-exiftool-perl
 ```
2. Install Python and project dependencies:
```bash
uv sync
```

## How to use the application:
Run the application through `uv`:
```bash
  uv run main.py --video data/video1.MP4  
```
### Parameters:
- `--video` - required. Path to the source video file.
- `--ref-lat` - optional. Manual reference point latitude in decimal degrees.
- `--ref-lon` - optional. Manual reference point longitude in decimal degrees.
- `--ref-time` - optional. Video time for the manual reference point. Accepts HH:MM:SS, MM:SS, or seconds. Defaults to 0 when --ref-lat and --ref-lon are provided.
- `--frame-step` - optional. Read every Nth video frame. Defaults to 2.
- `--resize-width` - optional. Resize frames to this width before Optical Flow. Defaults to 640.
- `--limit-to-seconds` - optional. Process video frames only up to this timestamp in seconds. For tests.
- `--log-level` - optional. Logging verbosity

## How it works:
### Resolve ReferencePoint:
From the video:
 - From metadata:
   - If the video has GPS metadata, the application will use it to resolve a reference point at video time `0`. exiftool is used

The GPS data from subtitles is not used for prediction - it is used only for validation or to resolve a reference point.

The application always processes the video from the first frame, but the geolocation anchor can be set at any known video timestamp.
This allows the trajectory to be corrected relative to a known object or frame, not necessarily relative to the first frame.

By default, the application reads every 2nd frame and resizes frames to 640px width before Optical Flow to improve performance.

## Technology Choices

- **Python 3.12** — chosen because the required computer vision libraries support it well. For example, `opencv-python` provides prebuilt packages for Python 3.12: https://pypi.org/project/opencv-python/
