from contextlib import asynccontextmanager
from pathlib import Path
from queue import Full
from shutil import rmtree

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse

from rskd.app.execution import execute_job
from rskd.app.jobs import JobRegistry
from rskd.app.processing import process_video
from rskd.app.schemas import JobCreated, JobResponse
from rskd.app.storage import save_upload
from rskd.app.validation import validate_video
from rskd.app.worker import BackgroundWorker


@asynccontextmanager
async def lifespan(application: FastAPI):
    worker = BackgroundWorker(max_pending=4)
    worker.start()
    application.state.worker = worker

    try:
        yield
    finally:
        worker.shutdown()


app = FastAPI(
    title="Video Processing Service",
    version="0.1.0",
    lifespan=lifespan,
)

registry = JobRegistry()
storage_root = Path("outputs/jobs")


@app.get("/health")
def health():
    return {
        "status": "ok",
        "version": app.version,
        "ready": False,
    }


@app.post(
    "/uploads",
    response_model=JobCreated,
    status_code=202,
)
def upload_video(file: UploadFile):
    job = registry.create()

    job_dir = storage_root / job.job_id
    input_path = job_dir / "input.video"

    try:
        save_upload(file.file, input_path)
        validate_video(input_path)

    except ValueError as exc:
        registry.fail(job.job_id, str(exc))
        rmtree(job_dir, ignore_errors=True)

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except OSError as exc:
        registry.fail(job.job_id, "Storage failure")
        rmtree(job_dir, ignore_errors=True)

        raise HTTPException(
            status_code=500,
            detail="Unable to store upload",
        ) from exc

    finally:
        file.file.close()

    try:
        app.state.worker.submit(
            lambda: execute_job(
                registry,
                job.job_id,
                lambda report: process_video(input_path, report),
            )
        )

    except Full as exc:
        registry.fail(job.job_id, "Queue is full")
        rmtree(job_dir, ignore_errors=True)

        raise HTTPException(
            status_code=503,
            detail="Processing queue is full",
        ) from exc

    try:
        app.state.worker.submit(
            lambda: execute_job(
                registry,
                job.job_id,
                lambda report: process_video(input_path, report),
            )
        )

    except Full as exc:
        registry.fail(job.job_id, "Queue is full")
        rmtree(job_dir, ignore_errors=True)

        raise HTTPException(
            status_code=503,
            detail="Processing queue is full",
        ) from exc

    try:
        app.state.worker.submit(
            lambda: execute_job(
                registry,
                job.job_id,
                lambda report: process_video(input_path, report),
            )
        )

    except Full as exc:
        registry.fail(job.job_id, "Queue is full")
        rmtree(job_dir, ignore_errors=True)

        raise HTTPException(
            status_code=503,
            detail="Processing queue is full",
        ) from exc

    return JobCreated(job_id=job.job_id)


@app.get(
    "/jobs/{job_id}",
    response_model=JobResponse,
)
def get_job(job_id: str):
    job = registry.get(job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    return job


@app.get("/results/{job_id}")
def get_result(job_id: str):
    job = registry.get(job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    if job.status != "completed":
        raise HTTPException(
            status_code=409,
            detail="Result is not available",
        )

    result_path = storage_root / job.job_id / "result.video"

    if not result_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Result file not found",
        )

    return FileResponse(
        path=result_path,
        media_type="application/octet-stream",
    )
