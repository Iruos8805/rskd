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
