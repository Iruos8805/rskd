from pathlib import Path
from typing import BinaryIO

MAX_UPLOAD_BYTES = 100 * 1024 * 1024
CHUNK_SIZE = 1024 * 1024


def save_upload(
    source: BinaryIO,
    destination: Path,
    max_bytes: int = MAX_UPLOAD_BYTES,
) -> int:
    destination.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    total_bytes = 0

    try:
        with destination.open("xb") as target:
            try:
                while chunk := source.read(CHUNK_SIZE):
                    total_bytes += len(chunk)

                    if total_bytes > max_bytes:
                        raise ValueError("Upload exceeds size limit")

                    target.write(chunk)

                if total_bytes == 0:
                    raise ValueError("Upload is empty")

            except Exception:
                target.close()
                destination.unlink(missing_ok=True)
                raise

    except FileExistsError:
        raise ValueError("Destination already exists") from None

    return total_bytes
