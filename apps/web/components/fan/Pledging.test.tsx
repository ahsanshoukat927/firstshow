import { cleanup, fireEvent, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";

import { createPledge } from "@/lib/actions";
import type { Pledge } from "@/lib/api";

import { ToastProvider } from "../ui/Toast";
import { PledgeForm } from "./PledgeForm";
import { PledgeScreen } from "./PledgeScreen";
import { ShowTimePicker } from "./ShowTimePicker";
import { birmingham, renderScreen, showTime } from "./test-data";

vi.mock("@/lib/actions", () => ({ createPledge: vi.fn() }));
const create = vi.mocked(createPledge);

beforeEach(() => void create.mockReset().mockResolvedValue(undefined));
afterEach(cleanup);
const page = () => document.body.textContent;

const friday = { ...showTime, id: "2", starts_at: "2025-03-07T19:30:00Z", target_seats: 190 };
const showPicker = (props: object = {}) =>
  renderScreen(
    <ShowTimePicker film="film-one" city={birmingham} showTimes={[friday, showTime]} {...props} />,
  );

test("FR-PLG-01: each show time has its own target in seats, and one must be picked", () => {
  showPicker();
  expect(page()).toContain("93 of 190 seats pledged");
  expect(page()).toContain("93 of 150 seats pledged");
  expect(page()).toContain("Why are some targets higher?");
  fireEvent.click(screen.getByRole("button", { name: "Continue" }));
  expect(screen.getByRole("alert").textContent).toBe("Pick a show time first.");

  const saturday = screen.getByRole("button", { name: /Sat 8 Mar/ });
  fireEvent.click(saturday);
  expect(saturday.getAttribute("aria-pressed")).toBe("true");
  expect(screen.queryByRole("alert")).toBeNull();
  const go = screen.getByRole("link", { name: "Pledge for Sat 8 Mar, 7:30 pm" });
  expect(go.getAttribute("href")).toBe("/films/film-one/pledge?city=birmingham&show=1");
});

test("a show time from a shared link is already picked", () => {
  showPicker({ initial: "2" });
  expect(screen.getByRole("link", { name: "Pledge for Fri 7 Mar, 7:30 pm" })).toBeTruthy();
});

const showForm = (props: object = {}) =>
  renderScreen(
    <ToastProvider>
      <PledgeForm
        film="film-one"
        city={birmingham}
        showTime={showTime}
        deadline="2025-02-20T12:00:00Z"
        initialSeats={2}
        {...props}
      />
    </ToastProvider>,
  );

test("shows the price, fee and total per seat, including VAT", () => {
  showForm();
  expect(page()).toContain("2 seats × £10.00£20.00");
  expect(page()).toContain("Booking fee · 2 seats × £1.00£2.00");
  expect(page()).toContain("Total, charged only if booked£22.00");
  expect(page()).toContain("All prices include VAT.");
  fireEvent.click(screen.getByRole("button", { name: "Fewer seats" }));
  expect(page()).toContain("1 seat × £10.00£10.00");
  expect(page()).toContain("Total, charged only if booked£11.00");
});

test("the target is in seats, with the deadline if there is one", () => {
  showForm();
  expect(page()).toContain("If 150 seats are pledged for this time by 20 Feb, the screening");
  cleanup();
  showForm({ deadline: null });
  expect(page()).toContain("If 150 seats are pledged for this time, the screening");
});

test("TC-08: stops at 6 seats and says why", async () => {
  showForm({ initialSeats: 5 });
  const more = screen.getByRole("button", { name: "More seats" });
  fireEvent.click(more);
  expect(more.getAttribute("aria-disabled")).toBe("true");
  fireEvent.click(more);
  expect(screen.getByText("Up to 6 seats per fan")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Continue to secure payment" }));
  await waitFor(() => expect(create).toHaveBeenCalledWith("film-one", "birmingham", "1", 6));
});

test("says when the show time has closed", async () => {
  create.mockResolvedValue({ code: "show_closed" });
  showForm();
  fireEvent.click(screen.getByRole("button", { name: "Continue to secure payment" }));
  expect((await screen.findByRole("alert")).textContent).toContain("stopped taking pledges");
});

const waiting: Pledge = {
  id: "p1",
  status: "pending_card",
  seats: 2,
  card_due_at: new Date(Date.now() + 29.5 * 60_000).toISOString(),
  created_at: "2025-02-03T12:00:00Z",
  film_slug: "film-one",
  film_title: "[FILM TITLE ONE]",
  release_date: "2025-03-07",
  city: birmingham,
  pledge_deadline_at: "2025-02-20T12:00:00Z",
  show_time: showTime,
  card: null,
  reusable_card: null,
};
const showPledge = (changes: Partial<Pledge> = {}, props: object = {}) =>
  renderScreen(
    <PledgeScreen pledge={{ ...waiting, ...changes }} hasPhone canAddPhone={false} {...props} />,
  );
const shareText = () =>
  new URL(
    screen.getByRole("link", { name: "Share on WhatsApp" }).getAttribute("href")!,
  ).searchParams.get("text");

test("until the card is saved, nothing says the fan pledged", () => {
  showPledge();
  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe(
    "Finish saving your card to hold these seats",
  );
  expect(page()).toContain("30 minutes left");
  expect(page()).toContain("£22.00");
  expect(page()).not.toMatch(/you pledged|i am bringing|now at/i);
  expect(shareText()).toMatch(/^Help bring \[FILM TITLE ONE\] to Birmingham\./);
  expect(shareText()).not.toMatch(/pledged/i);
  expect(shareText()).toContain("/films/film-one?city=birmingham&show=1");
  expect(screen.getByRole("link", { name: "Save your card" }).getAttribute("href")).toBe(
    "/pledges/p1/payment",
  );
});

test("TC-13: after the card form, it says confirming, not pledged, until Stripe tells us", () => {
  showPledge({}, { saving: true });
  expect(screen.getByRole("status").textContent).toContain("Confirming your card");
  expect(page()).not.toMatch(/pledged/i);
  cleanup();
  showPledge(
    { status: "active", card_due_at: null, card: { id: "c", brand: "visa", last4: "4242" } },
    { saving: true },
  );
  expect(page()).toContain("You pledged 2 seats");
  expect(page()).toContain("Saved card: Visa •••• 4242");
});

test("once the card is saved, the screen and message say pledged", () => {
  showPledge({ status: "active", card_due_at: null });
  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe("You pledged 2 seats");
  expect(page()).toContain("Birmingham is now at 93 of 150 seats");
  expect(page()).toContain("Pledged 32 days before release");
  expect(page()).toContain("57 more seats needed. Join me.");
  expect(page()).toContain("We message you on WhatsApp when Birmingham reaches 150 seats, or on 20 Feb");
  expect(shareText()).toMatch(/^I pledged to bring/);
});

test("an expired pledge says nothing was charged and offers another try", () => {
  showPledge({ status: "expired", card_due_at: null });
  expect(page()).toContain("nothing was charged");
  expect(screen.getByRole("link", { name: "Pledge again" }).getAttribute("href")).toBe(
    "/films/film-one/pledge?city=birmingham&show=1",
  );
  cleanup();
  showPledge({ status: "expired", show_time: { ...showTime, status: "booked" } });
  expect(screen.queryByRole("link", { name: "Pledge again" })).toBeNull();
});

test("email fans are offered to add a phone", () => {
  showPledge();
  expect(screen.queryByRole("link", { name: "Add your phone" })).toBeNull();
  cleanup();
  showPledge({}, { canAddPhone: true, hasPhone: false });
  expect(screen.getByRole("link", { name: "Add your phone" }).getAttribute("href")).toBe(
    "/add-phone?next=%2Fpledges%2Fp1",
  );
});
