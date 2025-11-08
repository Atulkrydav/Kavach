// content.js
const API_URL = "http://127.0.0.1:8000/analyze"; // update to ngrok/https URL when deployed
const SCAN_INTERVAL_MS = 2000;

async function analyzeText(text) {
  try {
    const resp = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
      mode: "cors"
    });
    if (!resp.ok) {
      console.error("Kavach API returned non-OK:", resp.status, resp.statusText);
      return null;
    }
    const data = await resp.json();
    return data;
  } catch (err) {
    console.error("Error connecting to Kavach API:", err);
    return null;
  }
}

async function scanAndBlur() {
  chrome.storage.local.get(["shieldEnabled"], async (data) => {
    if (!data.shieldEnabled) return;
    const nodes = document.querySelectorAll("p, span, div, li, blockquote");
    for (const node of nodes) {
      const text = node.innerText?.trim();
      if (!text || text.length < 5) continue;

      console.log("Kavach: analyzing →", text.slice(0,120));
      const result = await analyzeText(text);
      console.log("Kavach: result →", result);

      if (!result) continue;

      // Normalize label and confidence
      const label = (result.label || "").toString().toLowerCase();
      const confidence = Number(result.confidence || 0);

      // Only blur when backend explicitly returns "Toxic"
      if (label === "toxic") {
        node.style.setProperty("filter", "blur(8px)", "important");
        node.title = `Blurred (Toxic) — Kavach Shield`;
      } else {
        // remove any previous blur (in case content changed)
        node.style.removeProperty("filter");
        node.title = "";
      }
    }
  });
}

setInterval(scanAndBlur, SCAN_INTERVAL_MS);
