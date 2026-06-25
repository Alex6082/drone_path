from drone_path.motion.models import MotionEstimate
from drone_path.optical_flow.models import OpticalFlowResult


class MotionEstimator:
    def __init__(self) -> None:
        self.total_dx_pixels = 0.0
        self.total_dy_pixels = 0.0

    def update(self, optical_flow_result: OpticalFlowResult) -> MotionEstimate:
        # invert the flow direction, since the drone is moving in the opposite direction than the camera
        drone_dx_pixels = -optical_flow_result.dx_pixels
        drone_dy_pixels = -optical_flow_result.dy_pixels

        # accumulate the total motion
        self.total_dx_pixels += drone_dx_pixels
        self.total_dy_pixels += drone_dy_pixels

        return MotionEstimate(
            dx_pixels=drone_dx_pixels,
            dy_pixels=drone_dy_pixels,
            total_dx_pixels=self.total_dx_pixels,
            total_dy_pixels=self.total_dy_pixels,
        )
