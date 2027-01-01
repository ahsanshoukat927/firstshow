import { act, cleanup, fireEvent, screen, waitFor } from "@testing-library/react";
import type { ReactNode } from "react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";

import { chooseSavedCard, startCardSetup } from "@/lib/actions";

import { CardForm, problemCode } from "./CardForm";
import { PaymentForm } from "./PaymentForm";
import { renderScreen } from "./test-data";

const push = vi.hoisted(() => vi.fn());
const stripe = vi.hoisted(() => ({ submit: vi.fn(), confirmSetup: vi.fn(), load: vi.fn() }));
vi.mock("next/navigation", () => ({ useRouter: () => ({ push }) }));
vi.mock("next/dynamic", () => ({ default: () => CardForm }));
vi.mock("@/lib/actions", () => ({ chooseSavedCard: vi.fn(), startCardSetup: vi.fn() }));
vi.mock("@stripe/stripe-js/pure", () => ({ loadStripe: stripe.load }));
vi.mock("@stripe/react-stripe-js", async () => {
  const { useEffect } = await import("react");
  return {
    Elements: ({ children }: { children: ReactNode }) => children,
    useStripe: () => stripe,
    useElements: () => stripe,
    PaymentElement: ({ onReady }: { onReady: () => void }) => {
      useEffect(() => onReady(), []); // eslint-disable-line react-hooks/exhaustive-deps
      return <div>Stripe fields</div>;
    },
  };
});

beforeEach(() => {
  vi.resetAllMocks();
  vi.stubEnv("NEXT_PUBLIC_PAYMENT_KEY", "pk_test_x");
  stripe.load.mockResolvedValue({});
  stripe.submit.mockResolvedValue({});
  stripe.confirmSetup.mockResolvedValue({ setupIntent: { status: "succeeded" } });
  vi.mocked(startCardSetup).mockResolvedValue({ clientSecret: "secret" });
});
afterEach(() => {
  cleanup();
  vi.unstubAllEnvs();
});

const visa = { id: "c1", brand: "visa", last4: "4242" };
const show = (props: object = {}) =>
  act(async () =>
    renderScreen(
      <PaymentForm pledge="p1" currency="GBP" savedCard={null} notConfirmed={false} {...props} />,
    ),
  );
const agree = () => fireEvent.click(screen.getByRole("checkbox"));
const press = (name: string) => fireEvent.click(screen.getByRole("button", { name }));
const alert = async () => (await screen.findByRole("alert")).textContent;

test("FR-PAY-01: saves the card with Stripe, then waits for our server to hear about it", async () => {
  await show();
  agree();
  press("Save card and pledge");
  await waitFor(() => expect(push).toHaveBeenCalledWith("/pledges/p1?saving=1"));
  expect(stripe.confirmSetup).toHaveBeenCalledWith(
    expect.objectContaining({ clientSecret: "secret", redirect: "if_required" }),
  );
});

test("nothing is sent until the fan agrees to the terms, which are not ticked for them", async () => {
  await show();
  expect(screen.getByRole("checkbox")).toHaveProperty("checked", false);
  press("Save card and pledge");
  expect(await alert()).toBe("Tick the box to agree to the pledge terms first.");
  expect(startCardSetup).not.toHaveBeenCalled();
});

test("a declined card says so, and the fan can try another", async () => {
  stripe.confirmSetup.mockResolvedValueOnce({
    error: { type: "card_error", code: "card_declined", decline_code: "generic_decline" },
  });
  await show();
  agree();
  press("Save card and pledge");
  expect(await alert()).toMatch(/^Your bank declined this card\. Nothing was charged\./);
  expect(push).not.toHaveBeenCalled();
  press("Save card and pledge");
  await waitFor(() => expect(push).toHaveBeenCalled());
});

test("each problem gets its own words", () => {
  const code = (type: "card_error" | "validation_error", code?: string, decline_code?: string) =>
    problemCode({ type, code, decline_code });
  expect(code("card_error", "setup_intent_authentication_failure")).toBe("not_confirmed");
  expect(code("card_error", "card_declined", "insufficient_funds")).toBe("insufficient_funds");
  expect(code("card_error", "expired_card")).toBe("expired_card");
  expect(code("validation_error", "incomplete_number")).toBe("check_details");
  expect(code("card_error")).toBe("failed");
});

test("a code we have no words for still gets a clear message", async () => {
  stripe.confirmSetup.mockResolvedValue({ error: { type: "api_error", code: "something_new" } });
  await show();
  agree();
  press("Save card and pledge");
  expect(await alert()).toBe("We couldn’t save your card. Nothing was charged. Please try again.");
});

test("says when Stripe's form can't load", async () => {
  stripe.load.mockRejectedValue(new Error("blocked"));
  await show();
  expect(await alert()).toContain("The card form didn’t load");
});

test("offers a saved card first, with a different card underneath", async () => {
  vi.mocked(chooseSavedCard).mockResolvedValue(undefined);
  await show({ savedCard: visa });
  expect(stripe.load).not.toHaveBeenCalled();
  expect(screen.getAllByRole("button").map((b) => b.textContent)).toEqual([
    "Use Visa •••• 4242",
    "Use a different card",
  ]);
  press("Use Visa •••• 4242");
  expect(await alert()).toContain("Tick the box");
  agree();
  press("Use Visa •••• 4242");
  await waitFor(() => expect(chooseSavedCard).toHaveBeenCalledWith("p1", "c1"));
  expect(startCardSetup).not.toHaveBeenCalled();
});

test("a saved card that no longer works leads to the card form", async () => {
  vi.mocked(chooseSavedCard).mockResolvedValue({ code: "card_not_available" });
  await show({ savedCard: visa });
  agree();
  press("Use Visa •••• 4242");
  expect(await alert()).toContain("Use a different card.");
  await act(async () => press("Use a different card"));
  expect(screen.getByText("Stripe fields")).toBeTruthy();
  expect(screen.queryByRole("alert")).toBeNull();
});

test("says so when the bank did not confirm the card on its own page", async () => {
  await show({ notConfirmed: true });
  expect(await alert()).toContain("couldn’t confirm it was you");
});
