const fileInput = document.querySelector("#certificate-file");
const result = document.querySelector("#file-result");
let selectionVersion = 0;

if (!globalThis.crypto?.subtle) {
    result.textContent = "PDF comparison is unavailable here. Open this page over HTTPS or on localhost.";
} else {
    fileInput.disabled = false;
    fileInput.addEventListener("change", async () => {
        const file = fileInput.files[0];
        const selection = ++selectionVersion;
        result.textContent = "";
        if (!file) return;

        result.textContent = "Checking PDF...";
        try {
            const digest = await crypto.subtle.digest("SHA-256", await file.arrayBuffer());
            const fingerprint = Array.from(new Uint8Array(digest), byte =>
                byte.toString(16).padStart(2, "0")
            ).join("");

            if (selection !== selectionVersion) return;
            result.textContent = fingerprint === fileInput.dataset.sha256
                ? "Match. This file matches the PDF fingerprint registered in Compellio."
                : "Mismatch. This file differs from the original registered PDF.";
        } catch {
            if (selection === selectionVersion) {
                result.textContent = "The browser could not read or check this file.";
            }
        }
    });
}
