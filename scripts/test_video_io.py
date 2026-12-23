from pathlib import Path

from rskd.video.reader import read_frames
from rskd.video.writer import open_video_writer
from rskd.video.metadata import load_video_info


source = Path("data/videos/MOT17-05-FRCNN-raw.webm")
destination = Path("outputs/sample.mp4")

info = load_video_info(source)

print("Input:", info)

with open_video_writer(
    destination,
    info.fps,
    info.width,
    info.height
) as writer:

    for number, frame in read_frames(source):
        writer.write(frame)

print("Output:", load_video_info(destination))