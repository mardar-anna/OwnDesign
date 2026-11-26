// Runs before the first paint, so the loading screen never appears after the page has already shown.
try {
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches && !sessionStorage.getItem("atelier-intro")) {
    sessionStorage.setItem("atelier-intro", "1");
    document.documentElement.classList.add("intro");
  }
} catch { /* storage blocked: skip the loading screen */ }
