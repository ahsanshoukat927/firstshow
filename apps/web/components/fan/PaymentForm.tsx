"use client";

import dynamic from "next/dynamic";
import { useTranslations } from "next-intl";
import { useState, useTransition } from "react";

import { chooseSavedCard } from "@/lib/actions";
import type { SavedCard } from "@/lib/api";

import { Button } from "../ui/Button";
import { PaymentProblem } from "./PaymentProblem";

function Loading() {
  return (
    <div role="status" className="text-body text-text-muted">
      {useTranslations("Payment")("loading")}
    </div>
  );
}

// Stripe's script is fetched only when a fan needs the form.
const CardForm = dynamic(() => import("./CardForm").then((m) => m.CardForm), {
  ssr: false,
  loading: Loading,
});

type PaymentFormProps = {
  pledge: string;
  currency: string;
  savedCard: SavedCard | null;
  /** The fan is back from their bank, which did not confirm the card. */
  notConfirmed: boolean;
};

export function PaymentForm({ pledge, currency, savedCard, notConfirmed }: PaymentFormProps) {
  const t = useTranslations("Payment");
  const [agreed, setAgreed] = useState(false);
  const [newCard, setNewCard] = useState(!savedCard);
  const [problem, setProblem] = useState(notConfirmed ? "not_confirmed" : undefined);
  const [pending, startTransition] = useTransition();

  const terms = (
    <label className="flex min-h-touch-min cursor-pointer items-start gap-3 text-small text-text-muted">
      <input
        type="checkbox"
        checked={agreed}
        onChange={(event) => {
          setAgreed(event.target.checked);
          setProblem(undefined);
        }}
        className="mt-0.5 size-[22px] shrink-0 accent-amber"
      />
      {t("agree")}
    </label>
  );
  if (savedCard && !newCard) {
    const reuse = () => {
      if (pending) return;
      if (!agreed) return setProblem("agree_first");
      setProblem(undefined);
      startTransition(async () => setProblem((await chooseSavedCard(pledge, savedCard.id))?.code));
    };
    return (
      <div className="flex flex-1 flex-col gap-4">
        {terms}
        <div className="mt-auto flex flex-col gap-2.5">
          {problem && <PaymentProblem code={problem} />}
          <Button onClick={reuse} disabled={pending}>
            {t("useSaved", { brand: savedCard.brand, last4: savedCard.last4 })}
          </Button>
          <Button
            variant="outline"
            disabled={pending}
            onClick={() => {
              setProblem(undefined);
              setNewCard(true);
            }}
          >
            {t("useDifferent")}
          </Button>
        </div>
      </div>
    );
  }

  return (
    <CardForm
      pledge={pledge}
      currency={currency}
      agreed={agreed}
      problem={problem}
      onProblem={setProblem}
    >
      {terms}
    </CardForm>
  );
}
