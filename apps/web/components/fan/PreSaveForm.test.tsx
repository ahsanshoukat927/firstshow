import { cleanup, fireEvent, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";

import { savePresave } from "@/lib/actions";
import type { Presave } from "@/lib/session";

import { PreSaveForm } from "./PreSaveForm";
import { birmingham, renderScreen } from "./test-data";

vi.mock("@/lib/actions", () => ({ savePresave: vi.fn() }));
const save = vi.mocked(savePresave);

beforeEach(() => void save.mockReset().mockResolvedValue(undefined));
afterEach(cleanup);

const fresh: Presave = { city: "birmingham", format: "cinema", alerts: false };
const show = (props: { initial?: Presave; saved?: boolean; hasPhone?: boolean } = {}) =>
  renderScreen(
    <PreSaveForm
      film="film-one"
      cityShown="birmingham"
      cities={[birmingham, { ...birmingham, slug: "london", name: "London" }]}
      initial={fresh}
      saved={false}
      hasPhone
      {...props}
    />,
  );

test("FR-FILM-03: saves the city, how to watch and alerts", async () => {
  show();
  fireEvent.change(screen.getByLabelText("Your city"), { target: { value: "london" } });
  fireEvent.click(screen.getByRole("radio", { name: "Either" }));
  fireEvent.click(screen.getByRole("checkbox"));
  fireEvent.click(screen.getByRole("button", { name: "Pre-save" }));
  await waitFor(() =>
    expect(save).toHaveBeenCalledWith("film-one", "birmingham", {
      city: "london",
      format: "either",
      alerts: true,
    }),
  );
});

test("alerts start unticked and are optional", async () => {
  show();
  expect(screen.getByRole("checkbox")).toHaveProperty("checked", false);
  fireEvent.click(screen.getByRole("button", { name: "Pre-save" }));
  await waitFor(() => expect(save).toHaveBeenCalledWith("film-one", "birmingham", fresh));
});

test("consent names the channel the alerts will use", () => {
  show();
  expect(screen.getByLabelText(/WhatsApp alerts about this film/)).toBeTruthy();
  cleanup();
  show({ hasPhone: false });
  expect(screen.getByLabelText(/email alerts about this film/)).toBeTruthy();
});

test("a saved film shows the earlier choices", () => {
  show({ saved: true, initial: { city: "london", format: "streaming", alerts: true } });
  expect(screen.getByLabelText("Your city")).toHaveProperty("value", "london");
  expect(screen.getByRole("radio", { name: "Streaming" })).toHaveProperty("checked", true);
  expect(screen.getByRole("checkbox")).toHaveProperty("checked", true);
  expect(screen.getByRole("button", { name: "Save changes" })).toBeTruthy();
});

test("keeps the choices if saving fails", async () => {
  save.mockResolvedValue({ code: "failed" });
  show();
  fireEvent.click(screen.getByRole("radio", { name: "Streaming" }));
  fireEvent.click(screen.getByRole("button", { name: "Pre-save" }));
  expect((await screen.findByRole("alert")).textContent).toContain("couldn’t save");
  expect(screen.getByRole("radio", { name: "Streaming" })).toHaveProperty("checked", true);
});
