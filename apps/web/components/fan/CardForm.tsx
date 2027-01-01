"use client";

import { Elements, PaymentElement, useElements, useStripe } from "@stripe/react-stripe-js";
import type { Appearance, StripeError } from "@stripe/stripe-js";
import { loadStripe } from "@stripe/stripe-js/pure";
import { useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import { type ReactNode, type SubmitEvent, useEffect, useState, useTransition } from "react";

import { startCardSetup } from "@/lib/actions";

import { Button } from "../ui/Button";
import { PaymentProblem } from "./PaymentProblem";

type CardFormProps = {
  pledge: string;
  currency: string;
  agreed: boolean;
  problem: string | undefined;
  onProblem: (code: string | undefined) => void;
  /** The terms, shown between the card fields and the button. */
  children: ReactNode;
};

/** Stripe's fields are in Stripe's own frame, so styles can't reach them: pass our tokens in. */
function readAppearance(): Appearance {
  const styles = getComputedStyle(document.documentElement);
  const token = (name: string) => styles.getPropertyValue(`--${name}`).trim();
  return {
    theme: "night",
    labels: "above",
    variables: {
      colorPrimary: token("amber"),
      colorBackground: token("surface"),
      colorText: token("text"),
      colorTextSecondary: token("text-muted"),
      colorTextPlaceholder: token("text-muted"),
      colorDanger: token("danger-text"),
      fontFamily: "Inter, system-ui, sans-serif",
      fontSizeBase: "16px",
      borderRadius: token("radius-md"),
      gridRowSpacing: token("space-3.5"),
      gridColumnSpacing: token("space-3"),
    },
    rules: {
      ".Label": { fontSize: "14px", fontWeight: "500", color: token("text") },
      ".Input": {
        padding: "14px",
        border: `1px solid ${token("border")}`,
        backgroundColor: token("surface"),
        boxShadow: "none",
      },
      ".Input:focus": {
        border: `1px solid ${token("amber")}`,
        boxShadow: `0 0 0 1px ${token("amber")}`,
      },
      ".Input--invalid": { border: `1px solid ${token("danger-text")}`, boxShadow: "none" },
    },
  };
}

/** Which of our messages fits. Stripe's own words are not translated, so they are not shown. */
export function problemCode(error: Pick<StripeError, "type" | "code" | "decline_code">) {
  // Stripe marks the wrong field itself.
  if (error.type === "validation_error") return "check_details";
  if (error.code === "setup_intent_authentication_failure") return "not_confirmed";
  if (error.code === "card_declined") {
    return error.decline_code === "insufficient_funds" ? "insufficient_funds" : "card_declined";
  }
  return error.code ?? "failed";
}

export function CardForm({ currency, ...props }: CardFormProps) {
  const { onProblem } = props;
  const [appearance] = useState(readAppearance);
  const [stripe] = useState(() => {
    const key = process.env.NEXT_PUBLIC_PAYMENT_KEY;
    // Stripe's floating test-mode button would cover the page.
    const options = { developerTools: { assistant: { enabled: false } } };
    return key ? loadStripe(key, options) : Promise.reject(new Error("No payment key"));
  });
  useEffect(() => {
    stripe.catch(() => onProblem("form_not_loaded"));
  }, [stripe, onProblem]);

  return (
    <Elements
      stripe={stripe}
      options={{
        mode: "setup",
        // British English until Urdu is added.
        locale: "en-GB",
        currency: currency.toLowerCase(),
        // Apple Pay and Google Pay count as cards, so Stripe shows them where they work.
        allowedPaymentMethodTypes: ["card"],
        appearance,
      }}
    >
      <Fields {...props} />
    </Elements>
  );
}

function Fields({ pledge, agreed, problem, onProblem, children }: Omit<CardFormProps, "currency">) {
  const t = useTranslations("Payment");
  const stripe = useStripe();
  const elements = useElements();
  const router = useRouter();
  const [ready, setReady] = useState(false);
  const [pending, startTransition] = useTransition();

  const save = async () => {
    if (!stripe || !elements) return;
    const checked = await elements.submit();
    if (checked.error) return onProblem(problemCode(checked.error));
    const setup = await startCardSetup(pledge);
    if (setup.problem) return onProblem(setup.problem.code);
    // Shows the bank's own 3D Secure step on top of this page if the bank asks for it.
    const { error } = await stripe.confirmSetup({
      elements,
      clientSecret: setup.clientSecret,
      confirmParams: { return_url: `${location.origin}/pledges/${pledge}` },
      redirect: "if_required",
    });
    if (error) return onProblem(problemCode(error));
    // Not "pledged" yet: that waits until Stripe has told our server.
    router.push(`/pledges/${pledge}?saving=1`);
  };

  const submit = (event: SubmitEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (pending || !ready) return;
    if (!agreed) return onProblem("agree_first");
    onProblem(undefined);
    startTransition(save);
  };

  return (
    <form method="post" onSubmit={submit} className="flex flex-1 flex-col gap-4">
      <div className="flex flex-col gap-3.5 rounded-xl border border-dashed border-text-muted p-4">
        <div className="text-caption font-normal text-text-muted">{t("hosted")}</div>
        {!ready && problem !== "form_not_loaded" && (
          <div role="status" className="text-body text-text-muted">
            {t("loading")}
          </div>
        )}
        <PaymentElement
          options={{
            layout: "tabs",
            defaultValues: { billingDetails: { address: { country: "GB" } } },
            wallets: { link: "never" },
            // Our own terms are next to the button.
            terms: { card: "never", applePay: "never", googlePay: "never" },
          }}
          onReady={() => setReady(true)}
          onLoadError={() => onProblem("form_not_loaded")}
        />
      </div>
      {children}
      <div className="mt-auto flex flex-col gap-2.5">
        {problem && <PaymentProblem code={problem} />}
        <Button type="submit" disabled={pending || !ready}>
          {t(pending ? "saving" : "submit")}
        </Button>
        <p className="text-center text-caption leading-[1.5] font-normal text-text-muted">
          {t("neverStored")}
        </p>
      </div>
    </form>
  );
}
