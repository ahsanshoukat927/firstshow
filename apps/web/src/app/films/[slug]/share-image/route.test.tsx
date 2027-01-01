// @vitest-environment node
import { NextRequest } from "next/server";
import { createTranslator } from "next-intl";
import { expect, test, vi } from "vitest";

import { film } from "@/components/fan/test-data";
import { getFilm } from "@/lib/api";

import messages from "../../../../../messages/en.json";
import { GET } from "./route";

vi.mock("@/lib/api", () => ({ getFilm: vi.fn() }));
vi.mock("next-intl/server", () => ({
  getTranslations: async () => createTranslator({ locale: "en", messages, namespace: "Share" }),
}));

const get = () =>
  GET(new NextRequest("http://localhost/films/film-one/share-image?city=birmingham&show=1"), {
    params: Promise.resolve({ slug: "film-one" }),
  });

test("draws a 1200 × 630 PNG", async () => {
  vi.mocked(getFilm).mockResolvedValue(film);
  const image = Buffer.from(await (await get()).arrayBuffer());
  expect(image.subarray(1, 4).toString()).toBe("PNG");
  expect([image.readUInt32BE(16), image.readUInt32BE(20)]).toEqual([1200, 630]);
});

test("a film that isn't showing has no picture", async () => {
  vi.mocked(getFilm).mockResolvedValue(null);
  expect((await get()).status).toBe(404);
});
