// Downloads the plan on screen as a PNG: the editor's own drawing, without grid, rulers or selection.
import { planBox } from "../plan.js";
import { planNodes, svg } from "./render.js";

const LONG_SIDE = 3000; // px
const NOTICE = "Conceptual plan. Not for construction.";
// An SVG turned into an image cannot see the page's stylesheet or web fonts, so it carries its own.
const STYLE = `
  text { font-family: Consolas, "Courier New", monospace; fill: #35332f; }
  .wall { stroke: #242523; stroke-linecap: square; } .wall.partition { stroke: #6b6d69; }
  .hit { stroke: none; } .room-hit { fill: none; } .gap { stroke: #fff; }
  .symbol { stroke: #242523; stroke-width: 3; fill: none; }
  .item rect { fill: #fff; stroke: #242523; stroke-width: 2; } .item.review rect { fill: #eef3ef; }
  .dim, .room-meta { fill: #5c5953; }
  .dim, .room-meta, .room-name { stroke: #fff; stroke-width: 6; paint-order: stroke; }
  .room-name, .title { font-family: Georgia, "Times New Roman", serif; fill: #000; }
`;

export function fileName(name, version) {
  const slug = (text) => text.toLowerCase().replace(/[^\p{L}\p{M}\p{N}]+/gu, "-").replace(/^-+|-+$/g, "");
  const base = [...slug(name)].slice(0, 60).join("").replace(/-+$/, "");
  return `${base || "floor-plan"}-${slug(version)}.png`;
}

// The page around the plan, in plan cm. Text is sized as if the longest side were 1200 px wide.
export function layout(box) {
  const scale = Math.max(box.w, box.h, 300) / 1200;
  const pad = 70 * scale;
  const header = 80 * scale;
  const w = Math.max(box.w + 2 * pad, 760 * scale); // wide enough for the title lines
  const h = box.h + 2 * pad + header;
  const view = { x: box.x + box.w / 2 - w / 2, y: box.y - pad - header, w, h };
  const pixels = LONG_SIDE / Math.max(w, h);
  return { scale, view, width: Math.round(w * pixels), height: Math.round(h * pixels) };
}

function drawing(plan, name, version) {
  const { scale, view, width, height } = layout(planBox(plan));
  const line = (text, y, size, cls) => svg("text", { x: view.x + 30 * scale, y: view.y + y * scale, "font-size": size * scale, class: cls }, text);
  const date = new Date().toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });
  const title = [...name];
  const node = svg("svg", { width, height, viewBox: `${view.x} ${view.y} ${view.w} ${view.h}` },
    svg("style", {}, STYLE),
    line(title.length > 50 ? `${title.slice(0, 49).join("")}…` : name, 40, 24, "title"),
    line(`${version} · ${date} · ${NOTICE}`, 66, 14),
    planNodes(plan, null, scale, true).flat(3).filter(Boolean),
  );
  // Control characters and half an emoji are not allowed in XML and would break the whole picture.
  const xml = new XMLSerializer().serializeToString(node).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, "").toWellFormed();
  return { xml, width, height };
}

export async function downloadPng(plan, { name, version }) {
  if (plan.walls.length + plan.furniture.length === 0) throw new Error("There is nothing to download yet. Draw a wall or add furniture first.");
  const { xml, width, height } = drawing(plan, name, version);
  const image = new Image();
  image.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(xml)}`;
  await image.decode();
  const canvas = Object.assign(document.createElement("canvas"), { width, height });
  const context = canvas.getContext("2d");
  context.fillStyle = "#fff";
  context.fillRect(0, 0, width, height);
  context.drawImage(image, 0, 0, width, height);
  const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/png"));
  if (!blob) throw new Error("This browser could not create the picture.");
  const url = URL.createObjectURL(blob);
  Object.assign(document.createElement("a"), { href: url, download: fileName(name, version) }).click();
  setTimeout(() => URL.revokeObjectURL(url), 60_000); // some browsers read the file after the click returns
}
