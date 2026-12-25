from io import BytesIO

import pytest

from rskd.app.storage import save_upload


def test_save_upload(tmp_path):
    source = BytesIO(b"example video")
    destination = tmp_path / "job" / "input.video"

    size = save_upload(source, destination)

    assert size == 13
    assert destination.read_bytes() == b"example video"


def test_empty_upload(tmp_path):
    destination = tmp_path / "input.video"

    with pytest.raises(ValueError, match="empty"):
        save_upload(BytesIO(b""), destination)

    assert not destination.exists()


def test_oversized_upload(tmp_path):
    destination = tmp_path / "input.video"

    with pytest.raises(ValueError, match="size limit"):
        save_upload(
            BytesIO(b"123456"),
            destination,
            max_bytes=5,
        )

    assert not destination.exists()


def test_exact_size_limit(tmp_path):
    destination = tmp_path / "input.video"

    size = save_upload(
        BytesIO(b"12345"),
        destination,
        max_bytes=5,
    )

    assert size == 5


def test_existing_file_not_overwritten(tmp_path):
    destination = tmp_path / "input.video"
    destination.write_bytes(b"original")

    with pytest.raises(ValueError, match="already exists"):
        save_upload(BytesIO(b"replacement"), destination)

    assert destination.read_bytes() == b"original"
