import { createTranslator } from "next-intl";
import { expect, test } from "vitest";

import { film, showTime } from "@/components/fan/test-data";

import messages from "../../messages/en.json";
import { previewText, sharedShowTime } from "./share";

const t = createTranslator({ locale: "en", messages, namespace: "Share" });

test("the preview says what is needed, never that the sender pledged", () => {
  expect(previewText(t, film, showTime)).toEqual({
    title: "Bring [FILM TITLE ONE] to Birmingham",
    description: "57 more seats needed. Pledge, pay only if it’s booked.",
  });
  expect(previewText(t, film, { ...showTime, status: "booked" }).title).toBe(
    "[FILM TITLE ONE] is booked in Birmingham",
  );
  expect(previewText(t, film, null).description).toContain("Pre-save it");
});

test("a shared show time that has closed falls back to the closest one", () => {
  expect(sharedShowTime(film, "1")).toBe(showTime);
  expect(sharedShowTime(film, "gone")).toBe(film.closest_show_time);
});
