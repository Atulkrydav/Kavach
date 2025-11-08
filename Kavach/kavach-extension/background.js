chrome.runtime.onInstalled.addListener(() => {
  chrome.storage.local.set({ shieldEnabled: true });
  console.log("Kavach Shield installed and enabled by default.");
});
