import csv
import json
import statistics
import subprocess
import time
from pathlib import Path

import httpx

BASE_URL = "http://localhost:8000"

SAMPLE = Path("samples/valid_05.mp4")

OUTPUT = Path("outputs/benchmark")

SERVICES = ("gateway", "processing")

RUNS = 3


def read_counter(service, counter):
    return subprocess.check_output(
        [
            "docker",
            "compose",
            "exec",
            "-T",
            service,
            "cat",
            f"/sys/fs/cgroup/{counter}",
        ],
        text=True,
    ).strip()


def read_counter_dict(service, counter):
    return {
        key: int(value)
        for key, value in (
            line.split()
            for line in read_counter(
                service, counter
            ).splitlines()
        )
    }


def read_resources():
    return {
        service: {
            "memory_current": int(
                read_counter(service, "memory.current")
            ),
            "memory_peak": int(
                read_counter(service, "memory.peak")
            ),
            "memory_limit": int(
                read_counter(service, "memory.max")
            ),
            "cpu_usec": read_counter_dict(
                service, "cpu.stat"
            )["usage_usec"],
            "oom": read_counter_dict(
                service, "memory.events"
            )["oom"],
            "oom_kill": read_counter_dict(
                service, "memory.events"
            )["oom_kill"],
        }
        for service in SERVICES
    }


def video_metadata():
    output = subprocess.check_output(
        [
            "ffprobe",
            "-v", "error",
            "-select_streams", "v:0",
            "-show_entries",
            (
                "stream=width,height,nb_frames:"
                "format=duration,size"
            ),
            "-of", "json",
            str(SAMPLE),
        ],
        text=True,
    )

    data = json.loads(output)

    return {
        "frames": int(
            data["streams"][0]["nb_frames"]
        ),
        "duration": float(
            data["format"]["duration"]
        ),
        "width": data["streams"][0]["width"],
        "height": data["streams"][0]["height"],
        "input_bytes": int(
            data["format"]["size"]
        ),
    }


def benchmark_run(client, run, metadata):
    before = read_resources()

    started = time.perf_counter()

    with SAMPLE.open("rb") as file:
        response = client.post(
            "/track",
            files={
                "file": (
                    SAMPLE.name,
                    file,
                    "video/mp4",
                )
            },
        )

    response.raise_for_status()

    job_id = response.json()["job_id"]

    deadline = started + 600

    while True:
        response = client.get(
            f"/track/{job_id}"
        )

        response.raise_for_status()

        job = response.json()

        status = job["status"]

        if status == "completed":
            break

        if status == "failed":
            raise RuntimeError(job)

        if time.perf_counter() > deadline:
            raise TimeoutError(job_id)

        time.sleep(0.25)

    elapsed = time.perf_counter() - started

    after = read_resources()

    download_start = time.perf_counter()

    response = client.get(
        f"/results/{job_id}"
    )

    response.raise_for_status()

    download_seconds = (
        time.perf_counter() - download_start
    )

    destination = OUTPUT / f"run_{run}.mp4"

    destination.write_bytes(response.content)

    cpu_seconds = sum(
        after[s]["cpu_usec"]
        - before[s]["cpu_usec"]
        for s in SERVICES
    ) / 1_000_000

    mib = 1024 ** 2

    result = {
        "run": run,
        "job_id": job_id,
        "frames": metadata["frames"],
        "video_seconds": metadata["duration"],
        "processing_seconds": round(elapsed, 3),
        "processing_fps": round(
            metadata["frames"] / elapsed, 3
        ),
        "real_time_factor": round(
            elapsed / metadata["duration"], 3
        ),
        "cpu_seconds": round(cpu_seconds, 3),
        "approx_average_cpu_cores": round(
            cpu_seconds / elapsed, 3
        ),
        "gateway_peak_mib": round(
            after["gateway"]["memory_peak"] / mib, 3
        ),
        "processing_peak_mib": round(
            after["processing"]["memory_peak"] / mib, 3
        ),
        "combined_peak_upper_bound_mib": round(
            sum(
                after[s]["memory_peak"]
                for s in SERVICES
            ) / mib, 3
        ),
        "combined_memory_limit_bytes": sum(
            after[s]["memory_limit"]
            for s in SERVICES
        ),
        "oom_events": sum(
            after[s]["oom"] - before[s]["oom"]
            for s in SERVICES
        ),
        "oom_kills": sum(
            after[s]["oom_kill"]
            - before[s]["oom_kill"]
            for s in SERVICES
        ),
        "track_count": len(
            job.get("tracks", [])
        ),
        "input_bytes": metadata["input_bytes"],
        "output_bytes": destination.stat().st_size,
        "download_seconds": round(
            download_seconds, 3
        ),
    }

    print(json.dumps(result, indent=2))

    return result


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)

    metadata = video_metadata()

    print("Video:", metadata)

    resources = read_resources()

    total_limit = sum(
        resources[s]["memory_limit"]
        for s in SERVICES
    )

    if total_limit > 8_000_000_000:
        raise RuntimeError(
            "Benchmark requires an 8 GB "
            "combined memory limit"
        )

    results = []

    with httpx.Client(
        base_url=BASE_URL,
        timeout=60.0,
    ) as client:
        health = client.get("/health")

        health.raise_for_status()

        assert health.json()["ready"] is True

        for run in range(1, RUNS + 1):
            print(f"\n=== RUN {run}/{RUNS} ===")

            results.append(
                benchmark_run(
                    client, run, metadata
                )
            )

    with (OUTPUT / "results.csv").open(
        "w", newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0]),
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n=== SUMMARY ===")

    for key in [
        "processing_seconds",
        "processing_fps",
        "real_time_factor",
        "cpu_seconds",
        "approx_average_cpu_cores",
        "download_seconds",
    ]:
        median = statistics.median(
            row[key] for row in results
        )

        print(f"Median {key}: {median:.3f}")

    peak = max(
        row["combined_peak_upper_bound_mib"]
        for row in results
    )

    print(f"Combined peak upper bound: {peak:.3f} MiB")

    print(
        "OOM kills:",
        sum(row["oom_kills"] for row in results),
    )


if __name__ == "__main__":
    main()
