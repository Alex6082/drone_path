import cv2
import numpy as np

from drone_path.frame_preprocessor import OpticalFlowFrame
from drone_path.optical_flow import create_optical_flow_engine


def _create_test_frame(width: int = 640, height: int = 480) -> np.ndarray:
    frame = np.zeros((height, width), dtype=np.uint8)

    # asymmetrical pattern is important:
    # it helps optical flow understand rotation direction
    cv2.circle(frame, (160, 120), 8, 255, -1)
    cv2.circle(frame, (480, 130), 10, 255, -1)
    cv2.circle(frame, (220, 360), 7, 255, -1)
    cv2.circle(frame, (500, 330), 9, 255, -1)

    cv2.rectangle(frame, (300, 200), (340, 240), 255, -1)
    cv2.line(frame, (100, 400), (250, 420), 255, 3)

    return frame


def _rotate_clockwise(frame: np.ndarray, angle_degrees: float) -> np.ndarray:
    height, width = frame.shape[:2]
    center = (width / 2, height / 2)

    # OpenCV uses positive angle as counter-clockwise,
    # so clockwise rotation requires negative angle.
    rotation_matrix = cv2.getRotationMatrix2D(
        center,
        -angle_degrees,
        1.0,
    )

    return cv2.warpAffine(
        frame,
        rotation_matrix,
        (width, height),
    )


def test_optical_flow_rotation_sign_for_clockwise_frame_rotation() -> None:
    rotate_degrees = 5.0

    optical_flow = create_optical_flow_engine()

    previous_image = _create_test_frame()
    current_image = _rotate_clockwise(previous_image, angle_degrees=rotate_degrees)

    previous_frame = OpticalFlowFrame(
        index=0,
        timestamp_seconds=0.0,
        image_gray=previous_image,
    )
    current_frame = OpticalFlowFrame(
        index=1,
        timestamp_seconds=1.0,
        image_gray=current_image,
    )

    optical_flow_result = optical_flow.calculate(previous_frame, current_frame)

    assert optical_flow_result is not None

    # print(f"optical rotation degrees - expected: {rotate_degrees}, result: {math.degrees(optical_flow_result.rotation_radians)}")

    assert optical_flow_result.rotation_radians > 0
