// Public pages: shared header, menu and footer, text reveals, the moving line and the clickable room.
import { $, h } from "./ui.js";

const SIGNUP = "auth.html?mode=signup&role=studio";
const SIGNIN = "auth.html";
const NAV = [["portfolio.html", "Portfolio"], ["specialties.html", "Features"], ["about.html", "About"], ["contact.html", "Contact"]];
const here = location.pathname.split("/").pop() || "index.html";
const current = (href) => (href === here ? { "aria-current": "page" } : {});
const arrow = () => h("img", { src: "img/gigi/arrow.svg", alt: "" });
const entry = (href, text, ...rest) => h("a", { href }, h("span", {}, text), ...rest);

const header = h(
  "header",
  { class: "site-head" },
  h("a", { class: "site-brand", href: "index.html" }, "ATELIER"),
  h(
    "div",
    { class: "site-actions" },
    h("a", { class: "pill", href: SIGNIN }, "Sign in"),
    h("button", { class: "menu-button", type: "button", "aria-expanded": "false", "aria-controls": "site-menu", "aria-label": "Menu" }, h("span"), h("span")),
  ),
);
const siteMenu = h(
  "div",
  { class: "site-menu", id: "site-menu", hidden: true },
  h("nav", { class: "menu-grid", "aria-label": "Main" }, NAV.map(([href, text]) => h("a", { href, ...current(href) }, h("span", {}, text), arrow()))),
  h("div", { class: "menu-base" }, entry(SIGNUP, "Create a studio", arrow()), entry(SIGNIN, "Sign in to my projects")),
);

const footerLink = ([href, text]) => h("a", { class: "fotter-menu-link w-inline-block", href, ...current(href) }, h("p", { class: "text-size-xsmall text-style-allcaps" }, text));
// Gigi's stylesheet places the three footer columns by these classes.
const footer = h(
  "footer",
  { class: "footer" },
  h("div", { class: "padding-vertical padding-large" }, h("div", { class: "padding-horizontal padding-medium" }, h(
    "div",
    { class: "footer-content" },
    h("div", { class: "footer-menu" }, footerLink(["specialties.html", "Features"]), footerLink(NAV[0])),
    h("a", { class: "footer-brand w-inline-block", href: "index.html" }, h("p", { class: "text-size-regular" }, "ATELIER")),
    h("div", { class: "footer-menu" }, footerLink(NAV[2]), footerLink(NAV[3])),
  ))),
);
$("main").before(header, siteMenu);
$("main").after(footer);

const button = $(".menu-button");
const menu = $("#site-menu");

function setMenu(open) {
  button.setAttribute("aria-expanded", String(open));
  menu.hidden = !open;
  document.body.classList.toggle("menu-open", open);
  // Keep keyboard and screen-reader focus inside the open menu.
  for (const part of document.querySelectorAll("body > main, body > footer")) part.inert = open;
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

// The moving line is decoration; a tap or click stops and restarts it (hovering pauses it too).
for (const strip of document.querySelectorAll(".looping-strip-wrap")) {
  strip.addEventListener("click", () => strip.classList.toggle("paused"));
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
