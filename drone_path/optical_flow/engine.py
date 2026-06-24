from abc import ABC, abstractmethod

from drone_path.frame_preprocessor import OpticalFlowFrame
from drone_path.optical_flow.models import OpticalFlowResult


class OpticalFlowEngine(ABC):
    @abstractmethod
    def calculate(
            self,
            previous_frame: OpticalFlowFrame,
            current_frame: OpticalFlowFrame,
    ) -> OpticalFlowResult | None:
        ...
