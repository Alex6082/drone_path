## How to configure the application:
1. Install dependencies:
- `uv` if it is not installed yet
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
 ```
- System dependencies:
```bash
sudo apt install ffmpeg libimage-exiftool-perl
 ```
2. Install Python and project dependencies:
```bash
uv sync
```

## How to use the application:
Run the application through `uv`:
```bash
  uv run main.py --video data/video1.MP4 --limit-to-seconds 60 --initial-altitude-meters 50 --initial-yaw-degrees -135.2
```
### Parameters:
- `--video` - required. Path to the source video file.
- `--ref-lat` - optional. Manual reference point latitude in decimal degrees.
- `--ref-lon` - optional. Manual reference point longitude in decimal degrees.
- `--ref-time` - optional. Video time for the manual reference point. Accepts HH:MM:SS, MM:SS, or seconds. Defaults to 0 when --ref-lat and --ref-lon are provided.
- `--frame-step` - optional. Read every Nth video frame. Defaults to 2.
- `--resize-width` - optional. Resize frames to this width before Optical Flow. Defaults to 640.
- `--limit-to-seconds` - optional. Process video frames only up to this timestamp in seconds. For tests.
- `--initial-altitude-meters` - optional. Initial drone altitude above ground in meters for pixel-to-meter motion conversion. Defaults to 70.0.
- `--horizontal-fov-degrees` - optional. Camera horizontal field of view in degrees for pixel-to-meter motion conversion. Defaults to 74.0.
- `--log-level` - optional. Logging verbosity

## How it works:
### Resolve ReferencePoint:
From the video:
 - From metadata:
   - If the video has GPS metadata, the application will use it to resolve a reference point at video time `0`. exiftool is used

For Optical Flow we use Lucas-Kanade Sparse Optical Flow algorithm - suits this task better because of its simplicity and speed.
We don’t need motion for every pixel. Our goal is to estimate the camera movement between frames,
so tracking a set of reliable feature points is faster, simpler, and sufficient for trajectory estimation.

For now, convertaion from pixels to meters motion is simplified: camera is looking straight down, ground is flat, altitude is constant.

The GPS data from subtitles is not used for prediction - it is used only for validation or to resolve a reference point.

The application always processes the video from the first frame, but the geolocation anchor can be set at any known video timestamp.
This allows the trajectory to be corrected relative to a known object or frame, not necessarily relative to the first frame.

By default, the application reads every 2nd frame and resizes frames to 640px width before Optical Flow to improve performance.

## Technology Choices

- **Python 3.12** — chosen because the required computer vision libraries support it well. For example, `opencv-python` provides prebuilt packages for Python 3.12: https://pypi.org/project/opencv-python/
