import { expect, test } from "vitest";

import { daysUntil, formatDay, formatMoney, formatShowTime, minutesUntil, youTubeId } from "./format";

test("show times use the city's clock, in winter and summer", () => {
  expect(formatShowTime("2025-03-08T19:30:00Z", "Europe/London")).toBe("Sat 8 Mar, 7:30 pm");
  expect(formatShowTime("2025-07-05T19:30:00Z", "Europe/London")).toBe("Sat 5 Jul, 8:30 pm");
  expect(formatShowTime("2025-03-08T00:05:00Z", "Europe/London")).toBe("Sat 8 Mar, 12:05 am");
});

test("a release date is the same day everywhere", () => {
  expect(formatDay("2026-12-18")).toBe("18 Dec");
});

test("days until a deadline", () => {
  const now = new Date("2026-12-01T12:00:00Z");
  expect(daysUntil("2026-12-20T12:00:00Z", now)).toBe(19);
  expect(daysUntil("2026-12-01T18:00:00Z", now)).toBe(1);
  expect(daysUntil("2026-11-30T12:00:00Z", now)).toBe(0);
});

test("money is shown from whole pence", () => {
  expect(formatMoney(1000, "GBP")).toBe("£10.00");
  expect(formatMoney(6605, "GBP")).toBe("£66.05");
});

test("minutes until a card is due", () => {
  const now = new Date("2026-12-01T12:00:00Z");
  expect(minutesUntil("2026-12-01T12:30:00Z", now)).toBe(30);
  expect(minutesUntil("2026-12-01T12:00:10Z", now)).toBe(1);
  expect(minutesUntil("2026-12-01T11:59:00Z", now)).toBe(0);
});

test("only real YouTube links are embedded", () => {
  expect(youTubeId("https://www.youtube.com/watch?v=aqz-KE-bpKQ")).toBe("aqz-KE-bpKQ");
  expect(youTubeId("https://youtu.be/aqz-KE-bpKQ?t=3")).toBe("aqz-KE-bpKQ");
  expect(youTubeId("https://evil.example/watch?v=aqz-KE-bpKQ")).toBeNull();
  expect(youTubeId("https://www.youtube.com/watch?v=x/../../y")).toBeNull();
  expect(youTubeId("not a link")).toBeNull();
  expect(youTubeId(null)).toBeNull();
});
