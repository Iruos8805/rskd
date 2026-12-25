import hashlib
import shutil
from pathlib import Path
from urllib.request import urlopen

MODEL_URL = (
    "https://huggingface.co/onnxmodelzoo/"
    "ssd_mobilenet_v1_10/resolve/main/"
    "ssd_mobilenet_v1_10.onnx"
)

MODEL_SHA256 = (
    "1fbcf47654165f2e0b5f1bdf3f123b9e"
    "9e1128cd6463717767b76ab4b5246f9a"
)

MODEL_PATH = Path("models/ssd_mobilenet_v1.onnx")


def calculate_checksum(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def download_model() -> None:
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    if MODEL_PATH.is_file() and calculate_checksum(MODEL_PATH) == MODEL_SHA256:
        print("Model already exists and checksum is valid.")
        return

    temporary_path = MODEL_PATH.with_suffix(".onnx.part")

    try:
        print("Downloading ONNX model...")

        with (
            urlopen(MODEL_URL, timeout=120) as response,
            temporary_path.open("wb") as destination,
        ):
            shutil.copyfileobj(response, destination)

        checksum = calculate_checksum(temporary_path)

        if checksum != MODEL_SHA256:
            raise RuntimeError(
                f"Model checksum mismatch: {checksum}"
            )

        temporary_path.replace(MODEL_PATH)

        print(f"Model downloaded and verified: {MODEL_PATH}")

    finally:
        temporary_path.unlink(missing_ok=True)


if __name__ == "__main__":
    download_model()
