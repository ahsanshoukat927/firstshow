import { expect, test } from "vitest";

import { safeNext, signInPath } from "./next-path";

test("keeps pages on this site", () => {
  const path = "/films/film-one/pre-save?city=birmingham";
  expect(safeNext(path)).toBe(path);
  const link = new URL(signInPath(path), "http://localhost");
  expect(safeNext(link.searchParams.get("next"))).toBe(path);
});

test.each([
  "https://evil.example",
  "//evil.example",
  "/\\evil.example",
  "/\t/evil.example",
  "/.//evil.example",
  "javascript:alert(1)",
  "",
  undefined,
  ["/a", "/b"],
])("never leaves the site: %j", (next) => {
  expect(safeNext(next, "/account")).toBe("/account");
});
