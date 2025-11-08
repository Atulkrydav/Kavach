const statusEl = document.getElementById("status");
const toggleBtn = document.getElementById("toggleBtn");

chrome.storage.local.get(["shieldEnabled"], (data) => {
  const isEnabled = data.shieldEnabled ?? true;
  statusEl.textContent = isEnabled ? "🟢 Enabled" : "🔴 Disabled";
  toggleBtn.textContent = isEnabled ? "Disable Shield" : "Enable Shield";
});

toggleBtn.addEventListener("click", () => {
  chrome.storage.local.get(["shieldEnabled"], (data) => {
    const newState = !data.shieldEnabled;
    chrome.storage.local.set({ shieldEnabled: newState });
    statusEl.textContent = newState ? "🟢 Enabled" : "🔴 Disabled";
    toggleBtn.textContent = newState ? "Disable Shield" : "Enable Shield";
  });
});
