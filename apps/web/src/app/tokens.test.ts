// @vitest-environment node
import { globSync, readFileSync } from "node:fs";

import { expect, test } from "vitest";

import tokens from "../../../../design/system/tokens.json";

const css = readFileSync("src/app/tokens.css", "utf8").replaceAll("\\", "");
const cssValue = (name: string) =>
  css
    .split("\n")
    .find((line) => line.trim().startsWith(`--${name}:`))
    ?.split(/:(.*)/)[1]
    .trim()
    .replace(/;$/, "");

test("colours, spacing, radii, shadows and sizes match tokens.json", () => {
  const all = [tokens.color, tokens.spacing, tokens.radius, tokens.shadow, tokens.size].flatMap(
    (group) => group.tokens,
  );
  for (const { name, value } of all) {
    expect(cssValue(name)?.toLowerCase(), name).toBe(value.toLowerCase());
  }
});

test("type styles match tokens.json", () => {
  for (const style of tokens.type.groups.flatMap((group) => group.styles)) {
    expect(cssValue(`text-${style.name}`), style.name).toBe(style.fontSize);
    expect(cssValue(`text-${style.name}--line-height`), style.name).toBe(`${style.lineHeight}`);
    expect(cssValue(`text-${style.name}--font-weight`), style.name).toBe(`${style.fontWeight}`);
  }
});

test("no hard-coded colours outside tokens.css", () => {
  const files = globSync("{src,components}/**/*.{ts,tsx,css}").filter(
    (file) => !/tokens\.(css|test\.ts)$/.test(file),
  );
  expect(files.length).toBeGreaterThan(10);
  for (const file of files) {
    expect(readFileSync(file, "utf8"), file).not.toMatch(
      /#[0-9a-f]{3,8}\b|\b(rgba?|hsla?|oklch|oklab)\(/i,
    );
  }
});
