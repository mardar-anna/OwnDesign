import assert from "node:assert/strict";
import { test } from "node:test";

import { fileName, layout } from "../js/editor/export.js";

test("the file name comes from the project name and version", () => {
  assert.equal(fileName("My Apartment", "v3"), "my-apartment-v3.png");
  assert.equal(fileName("דירה של דנה", "unsaved draft"), "דירה-של-דנה-unsaved-draft.png");
});

test("empty, unsafe and very long names still give a safe file name", () => {
  for (const name of ["", "   ", "../..", '<>:"/\\|?*', "\u0000\n"]) assert.equal(fileName(name, "v1"), "floor-plan-v1.png");
  assert.equal(fileName("../etc/passwd", "v1"), "etc-passwd-v1.png");
  assert.equal(fileName("a".repeat(500), "v12"), `${"a".repeat(60)}-v12.png`);
  assert.ok(fileName(`${"a".repeat(59)}😀😀`, "v1").isWellFormed());
});

test("the picture's longest side is 3000 px for tiny, huge, wide and tall plans", () => {
  for (const [w, h] of [[0, 0], [20, 10], [800, 500], [99_000, 300], [300, 99_000]]) {
    const { view, width, height } = layout({ x: -50, y: 40, w, h });
    assert.equal(Math.max(width, height), 3000, `${w}x${h}`);
    assert.ok(Number.isInteger(width) && Number.isInteger(height) && Math.min(width, height) > 0);
    assert.ok(view.x <= -50 && view.y <= 40 && view.x + view.w >= -50 + w && view.y + view.h >= 40 + h, "whole plan is inside");
  }
});
