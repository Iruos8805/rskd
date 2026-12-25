from enum import Enum

from pydantic import BaseModel, Field


class JobStatus(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class JobCreated(BaseModel):
    job_id: str
    status: JobStatus = JobStatus.QUEUED


class TrackSummaryResponse(BaseModel):
    track_id: int
    first_seen: float = Field(ge=0.0)
    last_seen: float = Field(ge=0.0)


class ProcessingResult(BaseModel):
    result_url: str
    tracks: list[TrackSummaryResponse] = Field(
        default_factory=list
    )


class JobResponse(BaseModel):
    job_id: str
    status: JobStatus
    progress: float = Field(default=0.0, ge=0.0, le=100.0)
    error: str | None = None
    result_url: str | None = None

    tracks: list[TrackSummaryResponse] = Field(
        default_factory=list
    )
