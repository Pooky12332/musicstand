// Refresh "Listen to again..." whenever the scanned album area changes
const scanArea = document.getElementById("album-cont");

async function refreshRecent() {
  try {
    const res = await fetch("/", { cache: "no-store" });
    if (!res.ok) return;

    const page = new DOMParser().parseFromString(await res.text(), "text/html");
    document.getElementById("recent").replaceWith(page.getElementById("recent"));
  } catch (err) {
    console.error("Could not refresh recent albums:", err);
  }
}

new MutationObserver(refreshRecent).observe(scanArea, { childList: true, subtree: true });