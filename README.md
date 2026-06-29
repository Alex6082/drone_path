## How to configure the application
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

## How to use the application
Run the application through `uv`:
```bash
  uv run main.py \
    --video data/video1.MP4 \
    --limit-to-seconds 30 \
    --initial-altitude-meters 50 \
    --initial-yaw-degrees -135.2 \
    --camera-pitch-degrees -5
```
### Parameters
- `--video` - required. Path to the source video file.
- `--ref-lat` - optional. Manual reference point latitude in decimal degrees.
- `--ref-lon` - optional. Manual reference point longitude in decimal degrees.
- `--ref-time` - optional. Video time for the manual reference point. Accepts HH:MM:SS, MM:SS, or seconds. Defaults to 0 when --ref-lat and --ref-lon are provided.
- `--frame-step` - optional. Read every Nth video frame. Defaults to 2.
- `--resize-width` - optional. Resize frames to this width before Optical Flow. Defaults to 640.
- `--limit-to-seconds` - optional. Process video frames only up to this timestamp in seconds. Usefull for tests.
- `--initial-altitude-meters` - optional. Initial drone altitude above ground in meters for pixel-to-meter motion conversion. Defaults to 70.0.
- `--initial-yaw-degrees` - optional. Initial yaw angle in degrees. Defaults to 0
- `--horizontal-fov-degrees` - optional. Camera horizontal field of view in degrees for pixel-to-meter motion conversion. Defaults to 74.0.
- `--camera-pitch-degrees` - optional. Fixed camera pitch (DJI convention: `0` means horizontal and `-90` - down) Defaults to -5
- `--reference-trajectory` - optional. `{0,1}` to enable/disable reference trajectory visualization. 
- `--log-level` - optional. Logging verbosity

### Output
Generates an interactive map with `folium` library.
Results are saved to `outputs` directory. 

## How it works
### Resolve Reference Point
The estimated trajectory must be anchored to known GPS coordinates.

By default, the application attempts to read the reference latitude and
longitude from the video metadata. If the video does not contain GPS metadata,
provide both coordinates manually:

```bash
  uv run main.py \
    --video data/video1.MP4 \
    --ref-lat 50.4501 \
    --ref-lon 30.5234
```
Use `--ref-time` if these coordinates correspond to a specific moment in the
video rather than its beginning:
```bash
  uv run main.py \
    --video data/video1.MP4 \
    --ref-lat 50.4501 \
    --ref-lon 30.5234 \
    --ref-time 00:15
```
`--ref-lat` and `--ref-lon` must always be provided together. 
`--ref-time` defaults to 0 seconds and cannot be used without both coordinates.

### Motion estimation
  The application tracks feature points using the Lucas–Kanade Optical Flow algorithm.

  Tracked image points are projected onto a flat ground plane using:
  - camera altitude
  - horizontal field of view
  - fixed camera pitch

### Assumptions and limitations
  - flat ground;
  - constant camera altitude;
  - fixed camera pitch;
  - zero camera roll;
  - known initial yaw;

  Ground projections more than 500 meters from the camera are ignored

The GPS trajectory embedded in the video subtitles is used only for comparison and visualization, not as input to the motion prediction.

The application always processes the video from the first frame, but the geolocation anchor can be set at any known video timestamp.
This allows the trajectory to be corrected relative to a known object or frame, not necessarily relative to the first frame.

By default, the application reads every 2nd frame and resizes frames to 640px width before Optical Flow to improve performance.

## Requirements
- **Python 3.12** — chosen because the required computer vision libraries support it well. For example, `opencv-python` provides prebuilt packages for Python 3.12: https://pypi.org/project/opencv-python/
- **exiftool** — for reading video metadata
- **ffmpeg** — for reading SRT for extracting GPS trajectory from them
