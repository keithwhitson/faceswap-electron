const sourceFile = document.getElementById("sourceFile");
const targetFile = document.getElementById("targetFile");
const sourcePreview = document.getElementById("sourcePreview");
const targetPreview = document.getElementById("targetPreview");
const resultPreview = document.getElementById("resultPreview");
const swapBtn = document.getElementById("swapBtn");
const downloadBtn = document.getElementById("downloadBtn");
const statusEl = document.getElementById("status");

let sourceBase64 = null;
let targetBase64 = null;
let resultBase64 = null;

function fileToBase64(file) {
  return new Promise((resolve, reject) => {
    const r = new FileReader();
    r.onload = () => resolve(r.result.split(",")[1]); // raw base64
    r.onerror = reject;
    r.readAsDataURL(file);
  });
}

function fileToPreview(file, imgEl) {
  const url = URL.createObjectURL(file);
  imgEl.src = url;
}

sourceFile.addEventListener("change", async () => {
  const file = sourceFile.files?.[0];
  if (!file) return;
  fileToPreview(file, sourcePreview);
  sourceBase64 = await fileToBase64(file);
});

targetFile.addEventListener("change", async () => {
  const file = targetFile.files?.[0];
  if (!file) return;
  fileToPreview(file, targetPreview);
  targetBase64 = await fileToBase64(file);
});

swapBtn.addEventListener("click", async () => {
  try {
    downloadBtn.disabled = true;
    resultPreview.src = "";
    statusEl.textContent = "Swapping… (try not to blink)";
    if (!sourceBase64 || !targetBase64) {
      statusEl.textContent = "Pick both images first.";
      return;
    }

    const out = await window.faceswap.swap({ sourceBase64, targetBase64 });
    resultBase64 = out.resultBase64;

    resultPreview.src = `data:image/png;base64,${resultBase64}`;
    statusEl.textContent = "Done.";
    downloadBtn.disabled = false;
  } catch (e) {
    statusEl.textContent = `Error: ${e.message}`;
  }
});

downloadBtn.addEventListener("click", () => {
  if (!resultBase64) return;
  const a = document.createElement("a");
  a.href = `data:image/png;base64,${resultBase64}`;
  a.download = "faceswap.png";
  a.click();
});