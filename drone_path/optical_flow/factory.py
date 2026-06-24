from drone_path.optical_flow.engine import OpticalFlowEngine
from drone_path.optical_flow.engines import LucasKanadeOpticalFlow


def create_optical_flow_engine() -> OpticalFlowEngine:
    return LucasKanadeOpticalFlow()
