const { contextBridge } = require("electron");

contextBridge.exposeInMainWorld("faceswap", {
  swap: async ({ sourceBase64, targetBase64 }) => {
    const res = await fetch("http://127.0.0.1:4815/swap", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sourceBase64, targetBase64 })
    });

    if (!res.ok) {
      const msg = await res.text();
      throw new Error(msg || `Backend error: ${res.status}`);
    }
    return res.json();
  }
});