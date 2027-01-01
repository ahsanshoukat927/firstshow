"use client";

import { useTranslations } from "next-intl";
import { type ReactNode, type SubmitEvent, useState, useTransition } from "react";

import { createPledge } from "@/lib/actions";
import type { City, ShowTime } from "@/lib/api";
import { formatDay, formatMoney } from "@/lib/format";
import type { Problem } from "@/lib/session";

import { Button } from "../ui/Button";
import { Card } from "../ui/Card";
import { Notice } from "../ui/Notice";
import { SeatStepper } from "../ui/SeatStepper";
import { useToast } from "../ui/Toast";

const MAX_SEATS = 6;

type PledgeFormProps = {
  film: string;
  city: City;
  showTime: ShowTime;
  deadline: string | null;
  initialSeats: number;
};

export function PledgeForm({ film, city, showTime, deadline, initialSeats }: PledgeFormProps) {
  const t = useTranslations("Pledge");
  const toast = useToast();
  const [seats, setSeats] = useState(initialSeats);
  const [problem, setProblem] = useState<Problem>();
  const [pending, startTransition] = useTransition();

  const { ticket_price_minor: price, booking_fee_minor: fee, currency } = showTime;
  const money = (minor: number) => formatMoney(minor, currency);

  const submit = (event: SubmitEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (pending) return;
    startTransition(async () =>
      setProblem(await createPledge(film, city.slug, showTime.id, seats)),
    );
  };

  return (
    <form method="post" onSubmit={submit} className="flex flex-1 flex-col gap-4">
      <Card className="flex items-center justify-between gap-3">
        <div>
          <div className="text-[15px] font-semibold">{t("seats")}</div>
          <div className="mt-0.5 text-small text-text-muted">
            {t("each", { price: money(price) })}
          </div>
        </div>
        <SeatStepper
          value={seats}
          max={MAX_SEATS}
          onChange={setSeats}
          onLimit={() => toast(t("limit"))}
        />
      </Card>

      <Card className="flex flex-col gap-3">
        <h2 className="text-[15px] font-semibold">{t("howTitle")}</h2>
        <ol className="flex flex-col gap-3">
          <Step n={1}>
            {t.rich("how1", { b: (words) => <b className="font-semibold">{words}</b> })}
          </Step>
          <Step n={2}>
            {t("how2", {
              target: showTime.target_seats,
              deadline: deadline ? formatDay(deadline, city.timezone) : "none",
            })}
          </Step>
          <Step n={3}>{t("how3")}</Step>
        </ol>
      </Card>

      <Card className="flex flex-col gap-2.5 text-body">
        <dl className="flex flex-col gap-2.5">
          <Line label={t("ticketsLine", { seats, price: money(price) })}>
            {money(seats * price)}
          </Line>
          <Line label={t("feeLine", { seats, price: money(fee) })}>{money(seats * fee)}</Line>
          <div className="flex justify-between gap-3 border-t border-border pt-2.5 text-[16px] font-semibold">
            <dt>{t("total")}</dt>
            <dd aria-live="polite">{money(seats * (price + fee))}</dd>
          </div>
        </dl>
        <p className="text-small text-text-muted">{t("vat")}</p>
      </Card>

      <div className="mt-auto flex flex-col gap-2.5">
        {problem && (
          <Notice kind="danger">{t(problem.code === "show_closed" ? "show_closed" : "failed")}</Notice>
        )}
        <Button type="submit" disabled={pending}>
          {t("submit")}
        </Button>
        <p className="text-center text-caption leading-[1.5] font-normal text-text-muted">
          {t("cardNote")}
        </p>
      </div>
    </form>
  );
}

function Step({ n, children }: { n: number; children: ReactNode }) {
  return (
    <li className="flex gap-3 text-body leading-[1.45]">
      <span
        aria-hidden="true"
        className="flex size-6 shrink-0 items-center justify-center rounded-pill bg-amber-tint text-[13px] font-semibold text-amber"
      >
        {n}
      </span>
      <span>{children}</span>
    </li>
  );
}

function Line({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="flex justify-between gap-3">
      <dt className="text-text-muted">{label}</dt>
      <dd>{children}</dd>
    </div>
  );
}
