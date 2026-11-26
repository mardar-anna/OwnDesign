// Public pages: menu, loading screen, text reveals and the clickable room.
const $ = (selector) => document.querySelector(selector);

const button = $(".menu-button");
const menu = $("#site-menu");

function setMenu(open) {
  button.setAttribute("aria-expanded", String(open));
  menu.hidden = !open;
  document.body.classList.toggle("menu-open", open);
  // Keep keyboard and screen-reader focus inside the open menu.
  for (const part of document.querySelectorAll("body > main, body > footer, body > .footer")) part.inert = open;
}

button.addEventListener("click", () => setMenu(menu.hidden));
menu.addEventListener("click", (event) => { if (event.target === menu || event.target.closest("a")) setMenu(false); });
document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape" || menu.hidden) return;
  setMenu(false);
  button.focus();
});

const points = document.querySelectorAll(".pt");
for (const point of points) {
  point.addEventListener("click", () => {
    for (const other of points) other.setAttribute("aria-pressed", String(other === point));
    $("#note-title").textContent = point.dataset.title;
    $("#note-text").textContent = point.dataset.note;
  });
}

const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;

// Loading screen: once per visit, home page only.
if (!calm && document.body.classList.contains("home")) {
  let seen = false;
  try { seen = sessionStorage.getItem("atelier-intro") === "1"; sessionStorage.setItem("atelier-intro", "1"); } catch { /* storage blocked: show it */ }
  if (!seen) {
    const loader = document.createElement("div");
    loader.className = "site-loader";
    loader.setAttribute("aria-hidden", "true");
    loader.textContent = "Loading";
    loader.addEventListener("animationend", () => loader.remove());
    document.body.classList.add("intro");
    document.body.append(loader);
  }
}

// Text and photos drop into place from the top as they scroll into view.
if (!calm && "IntersectionObserver" in window) {
  const observer = new IntersectionObserver((entries) => {
    let order = 0;
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.style.transitionDelay = `${Math.min(order++, 5) * 120}ms`;
      entry.target.classList.add("in");
      observer.unobserve(entry.target);
    }
  });
  for (const element of document.querySelectorAll("main :is(h1, h2, h3, p, li, .cta-row, .image-fill, .work-image):not(.sh *, .looping-strip-wrap *)")) {
    element.classList.add("reveal");
    observer.observe(element);
  }
}
