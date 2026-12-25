const input = document.getElementById("video-input");
const preview = document.getElementById("input-preview");
const fileName = document.getElementById("file-name");
const status = document.getElementById("status");
const error = document.getElementById("error");

const iris = document.getElementById("iris-lines");

for (let i = 0; i < 72; i++) {
    const line = document.createElementNS(
        "http://www.w3.org/2000/svg",
        "line"
    );

    line.setAttribute("x1", "200");
    line.setAttribute("y1", "39");
    line.setAttribute("x2", "200");
    line.setAttribute("y2", String(60 + i % 5 * 3));

    line.setAttribute(
        "transform",
        `rotate(${i * 5} 200 110)`
    );

    line.setAttribute(
        "stroke",
        i % 2 === 0 ? "#dc5942" : "#35100e"
    );

    line.setAttribute("stroke-width", "2");

    iris.appendChild(line);
}

let previewUrl = null;

input.addEventListener("change", () => {
    const file = input.files[0];

    if (!file) return;

    if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
    }

    previewUrl = URL.createObjectURL(file);

    preview.src = previewUrl;
    fileName.textContent = file.name;

    document.body.dataset.state = "selected";

    error.hidden = true;
    status.textContent = "INPUT RECORD SELECTED.";
});


const submitButton = document.getElementById("submit-button");
const outputPreview = document.getElementById("output-preview");
const progress = document.getElementById("progress");
const download = document.getElementById("download");

const trackRegistry = document.getElementById("track-registry");
const trackCount = document.getElementById("track-count");
const trackRows = document.getElementById("track-rows");
const emptyTracks = document.getElementById("empty-tracks");
const trackTableWrapper = document.getElementById("track-table-wrapper");


function formatSeconds(seconds) {
    return `${seconds.toFixed(2)} s`;
}


function renderTracks(tracks) {
    trackRows.replaceChildren();

    const sortedTracks = [...tracks].sort(
        (a, b) => a.track_id - b.track_id
    );

    trackCount.textContent = String(
        sortedTracks.length
    ).padStart(3, "0");

    emptyTracks.hidden = sortedTracks.length !== 0;
    trackTableWrapper.hidden = sortedTracks.length === 0;

    for (const track of sortedTracks) {
        const row = document.createElement("tr");

        const values = [
            `ID ${String(track.track_id).padStart(3, "0")}`,
            formatSeconds(track.first_seen),
            formatSeconds(track.last_seen),
            formatSeconds(
                track.last_seen - track.first_seen
            )
        ];

        for (const value of values) {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        }

        trackRows.appendChild(row);
    }

    trackRegistry.hidden = false;
}

function setState(state, message) {
    document.body.dataset.state = state;
    status.textContent = message;
}

function resetResult() {
    progress.value = 0;

    trackRegistry.hidden = true;
    trackRows.replaceChildren();
    trackCount.textContent = "000";
    emptyTracks.hidden = true;
    trackTableWrapper.hidden = false;

    outputPreview.pause();
    outputPreview.removeAttribute("src");
    outputPreview.load();

    download.hidden = true;
    download.removeAttribute("href");

    error.hidden = true;
    error.textContent = "";
}

function sleep(milliseconds) {
    return new Promise(resolve => {
        setTimeout(resolve, milliseconds);
    });
}

async function requestJSON(url, options = {}) {
    const response = await fetch(url, options);

    let data;

    try {
        data = await response.json();
    } catch {
        throw new Error(`Invalid server response (${response.status})`);
    }

    if (!response.ok) {
        const message = typeof data.detail === "string"
            ? data.detail
            : `Request failed (${response.status})`;

        throw new Error(message);
    }

    return data;
}

async function pollJob(jobId) {
    const deadline = Date.now() + 10 * 60 * 1000;

    while (Date.now() < deadline) {
        const job = await requestJSON(
            `/jobs/${encodeURIComponent(jobId)}`
        );

        progress.value = job.progress;

        if (job.status === "completed") {
            if (!job.result_url) {
                throw new Error("Result URL missing");
            }

            return job;
        }

        if (job.status === "failed") {
            throw new Error(job.error || "Processing failed");
        }

        if (job.status === "queued") {
            setState("processing", "RECORD QUEUED...");
        } else if (job.status === "processing") {
            setState(
                "processing",
                `PROCESSING RECORD... ${Math.round(job.progress)}%`
            );
        } else {
            throw new Error("Unknown job status");
        }

        await sleep(1000);
    }

    throw new Error("Timed out waiting for the result");
}

async function submitVideo() {
    const file = input.files[0];

    if (!file) return;

    submitButton.disabled = true;
    input.disabled = true;

    resetResult();

    try {
        setState("processing", "TRANSMITTING RECORD...");

        const form = new FormData();
        form.append("file", file);

        const created = await requestJSON("/uploads", {
            method: "POST",
            body: form
        });

        const job = await pollJob(created.job_id);

        outputPreview.src = job.result_url;

        renderTracks(job.tracks ?? []);

        download.href = job.result_url;
        download.download = "tracked-record.mp4";
        download.hidden = false;

        progress.value = 100;

        setState("completed", "RECORD PROCESSING COMPLETE.");

    } catch (exception) {
        error.textContent = exception.message;
        error.hidden = false;

        setState("failed", "RECORD PROCESSING FAILED.");

    } finally {
        input.disabled = false;
        submitButton.disabled = !input.files.length;
    }
}

input.addEventListener("change", () => {
    resetResult();
    submitButton.disabled = !input.files.length;
});

submitButton.addEventListener("click", submitVideo);
