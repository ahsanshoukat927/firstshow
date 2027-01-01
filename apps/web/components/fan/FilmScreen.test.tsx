import { cleanup, fireEvent, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";

import NotFound from "@/app/not-found";

import { FilmScreen } from "./FilmScreen";
import { FilmScreenSkeleton } from "./Skeletons";
import { birmingham, film, renderScreen, showTime } from "./test-data";

afterEach(cleanup);

const page = () => document.body.textContent;

test("shows the film, its closest show time and both actions", () => {
  renderScreen(<FilmScreen film={film} />);
  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe("[FILM TITLE ONE]");
  expect(page()).toContain("Urdu · Drama · 2h 14m · Releases 7 Mar");
  expect(page()).toContain("Sat 8 Mar, 7:30 pm · 93 of 150 seats · 41 fans");
  expect(page()).toContain("57 seats to go");
  expect(page()).toContain("Approved by the UK distributor for this city");
  expect(
    screen.getByRole("link", { name: "Pledge to bring it here" }).getAttribute("href"),
  ).toBe("/films/film-one/show-times?city=birmingham");
  expect(screen.getByRole("link", { name: "Pre-save" }).getAttribute("href")).toBe(
    "/films/film-one/pre-save?city=birmingham",
  );
});

test("a shared show time is carried on to the show times page", () => {
  renderScreen(<FilmScreen film={film} sharedShow="1" />);
  const link = screen.getByRole("link", { name: "Pledge to bring it here" });
  expect(link.getAttribute("href")).toBe("/films/film-one/show-times?city=birmingham&show=1");
});

test("a film the fan has pre-saved says so and lets them change it", () => {
  renderScreen(<FilmScreen film={film} preSaved />);
  expect(page()).toContain("You’ve pre-saved this film.");
  expect(screen.getByRole("link", { name: "Change your pre-save" })).toBeTruthy();
});

test("TC-06: shows demand so far, never a forecast", () => {
  renderScreen(<FilmScreen film={film} />);
  expect(screen.getByRole("heading", { name: "Demand so far" })).toBeTruthy();
  expect(page()).toContain("1,284verified fans");
  expect(page()).toContain("Across 9 UK cities");
  expect(page()).not.toMatch(/score|chance|forecast|%|pace/i);
});

test("with no demand yet, invites the first fan", () => {
  const empty = { ...showTime, seats_pledged: 0, fan_count: 0 };
  renderScreen(
    <FilmScreen
      film={{ ...film, closest_show_time: empty, demand: { verified_fans: 0, cities: 0 } }}
    />,
  );
  expect(page()).toContain("Be the first to pre-save or pledge.");
  expect(page()).toContain("0 of 150 seats · 0 fans");
});

test("a booked film says so and no longer takes pledges", () => {
  const booked = { ...showTime, status: "booked" as const, seats_pledged: 152, fan_count: 66 };
  renderScreen(
    <FilmScreen
      film={{ ...film, is_booked: true, closest_show_time: booked, show_times: [booked] }}
    />,
  );
  expect(page()).toContain("Birmingham reached 150. The screening is booked.");
  expect(screen.queryByRole("link", { name: "Pledge to bring it here" })).toBeNull();
});

test("before pledges open, gives the date and offers only pre-save", () => {
  renderScreen(
    <FilmScreen
      film={{
        ...film,
        closest_show_time: null,
        show_times: [],
        pledges_open_at: "2025-01-12T09:00:00Z",
      }}
    />,
  );
  expect(page()).toContain("Pledges open in Birmingham on 12 Jan.");
  expect(screen.queryByRole("link", { name: "Pledge to bring it here" })).toBeNull();
  expect(screen.getByRole("link", { name: "Pre-save" })).toBeTruthy();
});

test("YouTube loads only after the fan presses play", () => {
  renderScreen(<FilmScreen film={film} />);
  expect(document.querySelector("iframe")).toBeNull();
  fireEvent.click(screen.getByRole("button", { name: "Play official trailer" }));
  expect(screen.getByTitle("Official trailer").getAttribute("src")).toMatch(
    /^https:\/\/www\.youtube-nocookie\.com\/embed\/aqz-KE-bpKQ\?/,
  );
});

test("without a trailer there is no play button", () => {
  renderScreen(<FilmScreen film={{ ...film, trailer_url: null }} />);
  expect(screen.queryByRole("button")).toBeNull();
  expect(page()).toContain("The official trailer isn’t out yet");
});

test("the way back keeps the city", () => {
  renderScreen(<FilmScreen film={film} />);
  const back = screen.getByRole("link", { name: "Back to discover" });
  expect(back.getAttribute("href")).toBe(`/?city=${birmingham.slug}`);
});

test("loading and not found states", () => {
  renderScreen(<FilmScreenSkeleton />);
  expect(screen.getByRole("status", { name: "Loading film" })).toBeTruthy();
  cleanup();
  renderScreen(<NotFound />);
  expect(screen.getByRole("heading").textContent).toBe("This page isn’t showing");
  expect(screen.getByRole("link", { name: "See upcoming films" }).getAttribute("href")).toBe("/");
});
