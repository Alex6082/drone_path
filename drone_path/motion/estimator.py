from drone_path.motion.models import MotionEstimate
from drone_path.optical_flow.models import OpticalFlowResult


class MotionEstimator:
    def update(self, optical_flow_result: OpticalFlowResult) -> MotionEstimate:
        # invert the flow direction, since the drone is moving in the opposite direction than the camera
        drone_dx_pixels = -optical_flow_result.dx_pixels
        drone_dy_pixels = -optical_flow_result.dy_pixels
        drone_rotation_radians = -optical_flow_result.rotation_radians

        return MotionEstimate(
            dx_pixels=drone_dx_pixels,
            dy_pixels=drone_dy_pixels,
            rotation_radians=drone_rotation_radians,
        )
