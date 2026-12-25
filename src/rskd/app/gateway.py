import os
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse

SERVICE_URL = os.getenv(
    "PROCESSING_SERVICE_URL",
    "http://127.0.0.1:8001",
)


@asynccontextmanager
async def lifespan(application: FastAPI):
    async with httpx.AsyncClient(
        base_url=SERVICE_URL,
        timeout=30.0,
    ) as client:
        application.state.client = client
        yield


app = FastAPI(
    title="Video Processing Gateway",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health():
    try:
        response = await app.state.client.get("/health")

    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=503,
            detail="Processing service unavailable",
        ) from exc

    return JSONResponse(
        status_code=response.status_code,
        content=response.json(),
    )


async def forward_request(request: Request, path: str):
    client = app.state.client

    headers = {
        name: request.headers[name]
        for name in ("content-type", "content-length", "range")
        if name in request.headers
    }

    upstream_request = client.build_request(
        method=request.method,
        url=path,
        headers=headers,
        content=request.stream(),
        params=request.query_params,
    )

    try:
        response = await client.send(
            upstream_request,
            stream=True,
        )

    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=503,
            detail="Processing service unavailable",
        ) from exc

    response_headers = {
        name: response.headers[name]
        for name in (
            "content-type",
            "content-length",
            "content-range",
            "content-encoding",
            "accept-ranges",
            "content-disposition",
        )
        if name in response.headers
    }

    async def stream_response():
        try:
            async for chunk in response.aiter_raw():
                yield chunk
        finally:
            await response.aclose()

    return StreamingResponse(
        stream_response(),
        status_code=response.status_code,
        headers=response_headers,
    )


@app.post("/uploads")
async def upload_video(request: Request):
    return await forward_request(request, "/uploads")


@app.get("/jobs/{job_id}")
async def get_job(request: Request, job_id: str):
    return await forward_request(
        request,
        f"/jobs/{job_id}",
    )


@app.get("/results/{job_id}")
async def get_result(request: Request, job_id: str):
    return await forward_request(
        request,
        f"/results/{job_id}",
    )
