import { cleanup, fireEvent, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";

import { sendCode } from "@/lib/actions";
import type { ContactKind, Problem } from "@/lib/session";

import { ToastProvider } from "../ui/Toast";
import { CodeForm } from "./CodeForm";
import { renderScreen } from "./test-data";

vi.mock("@/lib/actions", () => ({ sendCode: vi.fn() }));

const send = vi.mocked(sendCode);
const check = vi.fn<(contact: string, code: string, next: string) => Promise<Problem | undefined>>();
const page = () => document.body.textContent;

beforeEach(() => {
  send.mockReset().mockResolvedValue(undefined);
  check.mockReset().mockResolvedValue(undefined);
});
afterEach(cleanup);

function show(kinds: ContactKind[] = ["phone", "email"]) {
  renderScreen(
    <ToastProvider>
      <CodeForm kinds={kinds} onCheck={check} next="/account" submitLabel="Sign in" />
    </ToastProvider>,
  );
}
const type = (label: string, value: string) =>
  fireEvent.change(screen.getByLabelText(label), { target: { value } });
const press = (name: string) => fireEvent.click(screen.getByRole("button", { name }));

async function enterCode(code: string) {
  type("WhatsApp number", "07700 900123");
  press("Send me a code");
  await screen.findByLabelText("Enter the 6-digit code");
  type("Enter the 6-digit code", code);
  press("Sign in");
}

test("FR-AUTH-01: sends a code, then checks it", async () => {
  show();
  await enterCode("123 456");
  await waitFor(() => expect(check).toHaveBeenCalledWith("07700 900123", "123456", "/account"));
  expect(send).toHaveBeenCalledWith("07700 900123");
  expect(page()).toContain("We sent a 6-digit code to 07700 900123.");
  expect(page()).toContain("The code lasts 10 minutes.");
});

test("the code can only be sent once it has 6 digits", async () => {
  show();
  await enterCode("12a34");
  expect(screen.getByRole("button", { name: "Sign in" })).toHaveProperty("disabled", true);
  expect(check).not.toHaveBeenCalled();
});

test.each<[Problem, string]>([
  [{ code: "wrong_code", tries_left: 2 }, "That code doesn’t match. You have 2 tries left."],
  [{ code: "wrong_code", tries_left: 1 }, "You have 1 try left."],
  [{ code: "expired_code" }, "That code has expired or was already used."],
  [{ code: "locked", retry_after: 900 }, "Too many wrong tries. Wait 15 minutes, then"],
  [{ code: "failed" }, "Something went wrong on our side."],
])("TC-02: explains %j", async (problem, words) => {
  check.mockResolvedValue(problem);
  show();
  await enterCode("123456");
  expect((await screen.findByRole("alert")).textContent).toContain(words);
  expect(screen.getByLabelText("Enter the 6-digit code").getAttribute("aria-invalid")).toBe("true");
});

test("a wrong code states the real limits: 5 tries, 15 minutes", async () => {
  check.mockResolvedValue({ code: "wrong_code", tries_left: 4 });
  show();
  await enterCode("123456");
  expect(await screen.findByText(/After 5 wrong tries, wait 15 minutes/)).toBeTruthy();
});

test.each<[Problem, string]>([
  [{ code: "invalid_contact" }, "start with + and the country code"],
  [{ code: "too_many_codes", retry_after: 1750 }, "Try again in 30 minutes."],
  [{ code: "not_sent" }, "We couldn’t send the code."],
])("stays on the number when no code was sent: %j", async (problem, words) => {
  send.mockResolvedValue(problem);
  show();
  type("WhatsApp number", "123");
  press("Send me a code");
  await waitFor(() => expect(page()).toContain(words));
  expect(screen.queryByLabelText("Enter the 6-digit code")).toBeNull();
});

test("sends another code and says so", async () => {
  show();
  await enterCode("123456");
  await waitFor(() =>
    expect(screen.getByRole("button", { name: "Send it again" })).toHaveProperty("disabled", false),
  );
  press("Send it again");
  expect(await screen.findByText("New code sent to your WhatsApp")).toBeTruthy();
  expect(send).toHaveBeenCalledTimes(2);
});

test("changing the number asks for a new code", async () => {
  show();
  await enterCode("123456");
  await waitFor(() => expect(check).toHaveBeenCalled());
  type("WhatsApp number", "07700 900124");
  expect(screen.queryByLabelText("Enter the 6-digit code")).toBeNull();
  expect(screen.getByRole("button", { name: "Send me a code" })).toBeTruthy();
});

test("email can be used instead, or on its own", () => {
  show();
  press("Use an email address instead");
  expect(screen.getByLabelText("Email address").getAttribute("type")).toBe("email");
  cleanup();
  show(["email"]);
  expect(screen.getByLabelText("Email address")).toBeTruthy();
  expect(screen.queryByRole("button", { name: /instead/ })).toBeNull();
});
