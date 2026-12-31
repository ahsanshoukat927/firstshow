import { cleanup, fireEvent, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";

import ErrorScreen from "@/app/error";

import { Discover, DiscoverLoading, Films } from "./Discover";
import { LanguageChips } from "./DiscoverFilters";
import { birmingham, film, renderScreen, showTime } from "./test-data";

const push = vi.hoisted(() => vi.fn());
vi.mock("next/navigation", () => ({ useRouter: () => ({ push }) }));

const fetchMock = vi.fn();
beforeEach(() => vi.stubGlobal("fetch", fetchMock));
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.resetAllMocks();
});

const reply = (body: unknown, status = 200) =>
  fetchMock.mockResolvedValueOnce(new Response(JSON.stringify(body), { status }));

test("lists films with the show time closest to its target", async () => {
  reply([film]);
  renderScreen(await Films({ city: birmingham, language: "ur" }));

  expect(String(fetchMock.mock.calls[0][0])).toMatch(/\/v1\/films\?city=birmingham&lang=ur$/);
  const card = screen.getByRole("link");
  expect(card.getAttribute("href")).toBe("/films/film-one?city=birmingham");
  expect(card.textContent).toContain("Sat 8 Mar, 7:30 pm · 93 of 150 seats · 41 fans");
  expect(card.textContent).toContain("Urdu · Drama · Releases 7 Mar");
  expect(card.textContent).toContain("Not booked in Birmingham yet");
  const bar = screen.getByRole("progressbar");
  expect(bar.getAttribute("aria-valuenow")).toBe("93");
  expect(bar.getAttribute("aria-valuemax")).toBe("150");
});

test("shows zero pledges, booked films and films that open later", async () => {
  reply([
    {
      ...film,
      slug: "none",
      closest_show_time: { ...showTime, seats_pledged: 0, fan_count: 0, target_seats: 80 },
    },
    { ...film, slug: "booked", is_booked: true },
    {
      ...film,
      slug: "later",
      closest_show_time: null,
      pledges_open_at: "2025-01-12T09:00:00Z",
    },
  ]);
  renderScreen(await Films({ city: birmingham }));
  const [none, booked, later] = screen.getAllByRole("link").map((card) => card.textContent);
  expect(none).toContain("0 of 80 seats · 0 fans");
  expect(booked).toContain("Booked in Birmingham");
  expect(later).toContain("Pledges open 12 Jan");
  expect(later).not.toContain("seats");
});

test("an empty language offers the way back to every film", async () => {
  reply([]);
  renderScreen(await Films({ city: birmingham, language: "pa" }));
  expect(screen.getByRole("heading").textContent).toBe("No Punjabi films in Birmingham yet");
  const back = screen.getByRole("link", { name: "See all films in Birmingham" });
  expect(back.getAttribute("href")).toBe("/?city=birmingham");
});

test("says so when no city has films", async () => {
  reply([]);
  renderScreen(await Discover({ searchParams: Promise.resolve({}) }));
  expect(screen.getByRole("heading", { name: "No films to show yet" })).toBeTruthy();
});

test("a failed request reaches the error screen instead of looking empty", async () => {
  reply({}, 500);
  await expect(Films({ city: birmingham })).rejects.toThrow("returned 500");

  const retry = vi.fn();
  const error = Object.assign(new Error("hidden details"), { digest: "12345" });
  renderScreen(<ErrorScreen error={error} retry={retry} />);
  expect(screen.getByRole("heading").textContent).toBe("Something went wrong on our side");
  expect(document.body.textContent).toContain("Reference 12345");
  expect(document.body.textContent).not.toContain("hidden details");
  fireEvent.click(screen.getByRole("button", { name: "Try again" }));
  expect(retry).toHaveBeenCalledOnce();
});

test("announces that films are loading", () => {
  renderScreen(<DiscoverLoading />);
  expect(screen.getByRole("status", { name: "Loading films" })).toBeTruthy();
});

test("language chips show the choice and keep the city", () => {
  renderScreen(<LanguageChips city="birmingham" language="ur" />);
  const pressed = () =>
    screen
      .getAllByRole("button")
      .filter((chip) => chip.getAttribute("aria-pressed") === "true")
      .map((chip) => chip.textContent);
  expect(pressed()).toEqual(["Urdu"]);
  fireEvent.click(screen.getByRole("button", { name: "Hindi" }));
  expect(push).toHaveBeenLastCalledWith("/?city=birmingham&lang=hi", { scroll: false });
  fireEvent.click(screen.getByRole("button", { name: "All" }));
  expect(push).toHaveBeenLastCalledWith("/?city=birmingham", { scroll: false });
});
