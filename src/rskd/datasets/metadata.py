from configparser import ConfigParser
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SequenceInfo:
    name: str
    image_dir: str
    fps: int
    num_frames: int
    width: int
    height: int
    image_ext: str

    @property
    def duration(self) -> float:
        return self.num_frames / self.fps


def load_sequence_info(path: Path) -> SequenceInfo:
    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(path)

    config = ConfigParser()
    config.read(path)

    seq = config["Sequence"]

    return SequenceInfo(
        name=seq["name"],
        image_dir=seq["imDir"],
        fps=seq.getint("frameRate"),
        num_frames=seq.getint("seqLength"),
        width=seq.getint("imWidth"),
        height=seq.getint("imHeight"),
        image_ext=seq["imExt"],
    )