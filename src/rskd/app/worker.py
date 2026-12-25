import logging
from collections.abc import Callable
from queue import Queue
from threading import Lock, Thread

logger = logging.getLogger(__name__)

Task = Callable[[], None]


class BackgroundWorker:
    def __init__(self, max_pending: int = 4):
        self._queue: Queue[Task | None] = Queue(
            maxsize=max_pending,
        )

        self._thread = Thread(
            target=self._run,
            name="background-worker",
            daemon=True,
        )

        self._lock = Lock()
        self._started = False
        self._closed = False

    def start(self) -> None:
        with self._lock:
            if self._closed:
                raise RuntimeError("Worker is closed")

            if not self._started:
                self._thread.start()
                self._started = True

    def submit(self, task: Task) -> None:
        with self._lock:
            if not self._started or self._closed:
                raise RuntimeError("Worker is not running")

            self._queue.put_nowait(task)

    def _run(self) -> None:
        while True:
            task = self._queue.get()

            try:
                if task is None:
                    return

                task()

            except Exception:
                logger.exception("Background task failed")

            finally:
                self._queue.task_done()

    def wait(self) -> None:
        self._queue.join()

    def shutdown(self) -> None:
        with self._lock:
            if self._closed:
                return

            self._closed = True
            started = self._started

        if started:
            self._queue.put(None)
            self._thread.join()
