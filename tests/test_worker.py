from queue import Full
from threading import Event, current_thread

import pytest

from rskd.app.worker import BackgroundWorker


@pytest.fixture
def worker():
    instance = BackgroundWorker(max_pending=2)
    instance.start()

    yield instance

    instance.shutdown()


def test_task_execution(worker):
    results = []

    worker.submit(lambda: results.append(1))
    worker.wait()

    assert results == [1]


def test_background_thread(worker):
    results = []

    worker.submit(
        lambda: results.append(current_thread().name)
    )
    worker.wait()

    assert results == ["background-worker"]


def test_fifo_execution(worker):
    results = []

    for value in range(3):
        worker.submit(
            lambda value=value: results.append(value)
        )
        worker.wait()

    assert results == [0, 1, 2]


def test_exception_recovery(worker):
    results = []

    def failing_task():
        raise ValueError("Example failure")

    worker.submit(failing_task)
    worker.submit(lambda: results.append("success"))

    worker.wait()

    assert results == ["success"]


def test_queue_capacity(worker):
    started = Event()
    release = Event()

    def blocking_task():
        started.set()
        release.wait(timeout=5)

    worker.submit(blocking_task)

    try:
        assert started.wait(timeout=2)

        worker.submit(lambda: None)
        worker.submit(lambda: None)

        with pytest.raises(Full):
            worker.submit(lambda: None)

    finally:
        release.set()

    worker.wait()


def test_submit_before_start():
    worker = BackgroundWorker()

    try:
        with pytest.raises(RuntimeError, match="not running"):
            worker.submit(lambda: None)
    finally:
        worker.shutdown()


def test_submit_after_shutdown(worker):
    worker.shutdown()

    with pytest.raises(RuntimeError, match="not running"):
        worker.submit(lambda: None)


def test_restart_after_shutdown(worker):
    worker.shutdown()

    with pytest.raises(RuntimeError, match="closed"):
        worker.start()


def test_shutdown_finishes_pending_tasks(worker):
    results = []

    worker.submit(lambda: results.append(1))
    worker.submit(lambda: results.append(2))

    worker.shutdown()

    assert results == [1, 2]
