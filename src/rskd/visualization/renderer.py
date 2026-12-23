from pathlib import Path

from rskd.datasets.metadata import SequenceInfo
from rskd.tracking.result import (
    TrackingResult,
    group_results_by_frame,
)
from rskd.video.metadata import load_video_info
from rskd.video.reader import read_frames
from rskd.video.writer import open_video_writer
from rskd.visualization.overlay import annotate_frame


def render_tracking_video(
    video_path: Path,
    output_path: Path,
    sequence_info: SequenceInfo,
    results: tuple[TrackingResult, ...],
) -> int:

    video_info = load_video_info(video_path)

    if video_path.resolve() == output_path.resolve():
        raise ValueError(
            "Input and output paths must be different"
        )

    if video_info.num_frames != sequence_info.num_frames:
        raise ValueError(
            "Video and sequence frame counts do not match"
        )

    scale_x = video_info.width / sequence_info.width
    scale_y = video_info.height / sequence_info.height

    grouped_results = group_results_by_frame(results)

    frames_written = 0

    with open_video_writer(
        path=output_path,
        fps=video_info.fps,
        width=video_info.width,
        height=video_info.height,
    ) as writer:

        for frame_id, frame in read_frames(video_path):

            frame_results = grouped_results.get(
                frame_id, []
            )

            annotate_frame(
                frame=frame,
                frame_id=frame_id,
                results=frame_results,
                scale_x=scale_x,
                scale_y=scale_y,
            )

            writer.write(frame)

            frames_written += 1

    if frames_written != sequence_info.num_frames:
        raise ValueError(
            "Unexpected number of decoded frames"
        )

    return frames_written


