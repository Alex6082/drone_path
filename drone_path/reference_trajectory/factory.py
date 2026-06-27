from drone_path.reference_trajectory.provider import ReferenceTrajectoryProvider
from drone_path.reference_trajectory.sources.srt import EmbeddedSrtReferenceTrajectorySource


def create_reference_trajectory_provider() -> ReferenceTrajectoryProvider:
    return ReferenceTrajectoryProvider(
        sources=[
            EmbeddedSrtReferenceTrajectorySource(),
        ]
    )
