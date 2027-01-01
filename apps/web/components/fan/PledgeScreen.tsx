import Link from "next/link";
import { useTranslations } from "next-intl";

import type { Pledge } from "@/lib/api";
import { daysUntil, formatDay, formatMoney, formatShowTime, minutesUntil } from "@/lib/format";
import { filmPath } from "@/lib/next-path";
import { seatsToGo, SITE_URL } from "@/lib/share";

import { Button } from "../ui/Button";
import { Card } from "../ui/Card";
import { Icon } from "../ui/Icon";
import { Message } from "./Message";

type PledgeScreenProps = {
  pledge: Pledge;
  hasPhone: boolean;
  /** Offer fans who joined by email to verify a number. */
  canAddPhone: boolean;
  /** The fan has just finished the card form, and Stripe has not told us yet. */
  saving?: boolean;
};

/** One pledge. It says "pledged" only once the card is saved. */
export function PledgeScreen({
  pledge,
  hasPhone,
  canAddPhone,
  saving = false,
}: PledgeScreenProps) {
  const t = useTranslations("MyPledge");
  const filmHref = filmPath(pledge.film_slug, pledge.city.slug);
  const open = pledge.show_time.status === "open";

  if (pledge.status === "expired" || pledge.status === "cancelled") {
    return (
      <main className="flex flex-1 flex-col gap-2.5">
        <Message
          icon="noTicket"
          title={t(`${pledge.status}Title`)}
          text={t(`${pledge.status}Text`)}
        />
        {open && <Button href={pledgeHref(pledge)}>{t("pledgeAgain")}</Button>}
        <Button variant="outline" href={filmHref}>
          {t("backToFilm")}
        </Button>
      </main>
    );
  }

  if (pledge.status === "pending_card" && saving) return <Saving pledge={pledge} />;

  return (
    <main className="flex flex-1 flex-col gap-4">
      {pledge.status === "active" ? <Pledged pledge={pledge} /> : <Waiting pledge={pledge} />}
      {open && <Share pledge={pledge} />}
      {canAddPhone && <AddPhone pledge={pledge} />}
      {pledge.status === "active" && open && <WhatNext pledge={pledge} hasPhone={hasPhone} />}
      <Link
        href={filmHref}
        className="mt-auto flex min-h-button-md items-center justify-center text-[15px] font-semibold"
      >
        {t("backToFilm")}
      </Link>
    </main>
  );
}

const pledgeHref = (pledge: Pledge) =>
  filmPath(pledge.film_slug, pledge.city.slug, { page: "pledge", show: pledge.show_time.id });

/** LiveRefresh replaces this as soon as the pledge counts. */
function Saving({ pledge }: { pledge: Pledge }) {
  const t = useTranslations("MyPledge");
  return (
    <main className="flex flex-1 flex-col gap-2.5">
      <div role="status" className="flex flex-1 flex-col">
        <Message icon="ticket" title={t("savingTitle")} text={t("savingText")} />
      </div>
      <Button variant="outline" href={filmPath(pledge.film_slug, pledge.city.slug)}>
        {t("backToFilm")}
      </Button>
    </main>
  );
}

function Waiting({ pledge }: { pledge: Pledge }) {
  const t = useTranslations("MyPledge");
  const { city, seats, show_time: show } = pledge;
  const perSeat = show.ticket_price_minor + show.booking_fee_minor;
  return (
    <>
      <div className="flex items-start gap-3">
        <span className="flex size-touch-min shrink-0 items-center justify-center rounded-pill bg-amber-tint text-amber">
          <Icon name="alert" size={22} />
        </span>
        <div>
          <h1 className="font-display text-[24px] leading-[1.15] font-bold">{t("waitingTitle")}</h1>
          {pledge.card_due_at && (
            <div className="mt-1 text-body font-semibold text-amber">
              {t("waitingTime", { minutes: minutesUntil(pledge.card_due_at) })}
            </div>
          )}
        </div>
      </div>
      <Card highlight className="flex flex-col gap-3">
        <div>
          <div className="font-display text-film-title">{pledge.film_title}</div>
          <div className="mt-1 text-body text-amber-tint-text">
            {t("where", {
              when: formatShowTime(show.starts_at, city.timezone),
              cinema: show.cinema,
              city: city.name,
            })}
          </div>
        </div>
        <div className="flex justify-between gap-3 text-body">
          <span>{t("seats", { seats })}</span>
          <Link
            href={pledgeHref(pledge)}
            className="-my-3 inline-flex min-h-touch-min items-center underline"
          >
            {t("changeSeats")}
          </Link>
        </div>
        <div className="flex justify-between gap-3 text-body font-semibold">
          <span>{t("total")}</span>
          <span>{formatMoney(seats * perSeat, show.currency)}</span>
        </div>
      </Card>
      <p className="text-body text-text-muted">{t("waitingText")}</p>
      <Button href={`/pledges/${pledge.id}/payment`}>{t("saveCard")}</Button>
    </>
  );
}

function Pledged({ pledge }: { pledge: Pledge }) {
  const t = useTranslations("MyPledge");
  const { city, show_time: show } = pledge;
  const daysBefore =
    pledge.release_date && daysUntil(pledge.release_date, new Date(pledge.created_at));
  return (
    <>
      <div className="flex items-center gap-3">
        <span className="flex size-touch-min shrink-0 items-center justify-center rounded-pill bg-success-bg text-success-icon">
          <Icon name="check" size={22} strokeWidth={2.5} />
        </span>
        <div>
          <h1 className="font-display text-[24px] leading-[1.15] font-bold">
            {t("title", { seats: pledge.seats })}
          </h1>
          <div className="mt-0.5 text-body text-text-muted">
            {t("progress", {
              city: city.name,
              pledged: show.seats_pledged,
              target: show.target_seats,
            })}
          </div>
        </div>
      </div>
      <div className="flex flex-col gap-3.5 rounded-2xl bg-amber p-5 text-on-amber">
        <div className="font-display text-[26px] leading-[1.15] font-bold">
          {t("cardTitle", { film: pledge.film_title, city: city.name })}
        </div>
        {Boolean(daysBefore) && (
          <div className="text-body font-medium">{t("pledgedBefore", { days: daysBefore || 0 })}</div>
        )}
        <div>
          <div
            role="progressbar"
            aria-label={t("cardProgress")}
            aria-valuemin={0}
            aria-valuemax={show.target_seats}
            aria-valuenow={Math.min(show.seats_pledged, show.target_seats)}
            className="h-2.5 overflow-hidden rounded-pill bg-on-amber/25"
          >
            <div
              className="h-full rounded-pill bg-on-amber"
              style={{ width: `${Math.min(100, (show.seats_pledged / show.target_seats) * 100)}%` }}
            />
          </div>
          <div className="mt-2 text-body font-semibold">
            {t("needed", { seats: seatsToGo(show) })}
          </div>
        </div>
      </div>
      {pledge.card && (
        <p className="text-body text-text-muted">
          {t("savedCard", { brand: pledge.card.brand, last4: pledge.card.last4 })}
        </p>
      )}
    </>
  );
}

function Share({ pledge }: { pledge: Pledge }) {
  const t = useTranslations("MyPledge");
  const share = useTranslations("Share");
  const pledged = pledge.status === "active";
  const path = filmPath(pledge.film_slug, pledge.city.slug, { show: pledge.show_time.id });
  const message = share(pledged ? "messagePledged" : "messageWaiting", {
    film: pledge.film_title,
    city: pledge.city.name,
    link: new URL(path, SITE_URL).href,
  });
  return (
    <div className="flex flex-col gap-2.5">
      <p className="text-body text-text-muted">{t("shareText", { city: pledge.city.name })}</p>
      <Button
        // While a card is missing, saving it is the next step, not sharing.
        variant={pledged ? "primary" : "secondary"}
        href={`https://wa.me/?text=${encodeURIComponent(message)}`}
        target="_blank"
        rel="noopener noreferrer"
      >
        {t("share")}
      </Button>
    </div>
  );
}

function AddPhone({ pledge }: { pledge: Pledge }) {
  const t = useTranslations("Account");
  return (
    <Card className="flex flex-col gap-3">
      <p className="text-body text-text-muted">{t("addPhoneText")}</p>
      <Button
        variant="outline"
        href={`/add-phone?next=${encodeURIComponent(`/pledges/${pledge.id}`)}`}
      >
        {t("addPhone")}
      </Button>
    </Card>
  );
}

function WhatNext({ pledge, hasPhone }: { pledge: Pledge; hasPhone: boolean }) {
  const t = useTranslations("MyPledge");
  return (
    <p className="rounded-lg border border-border bg-surface px-4 py-3.5 text-small text-text-muted">
      {t.rich("next", {
        b: (words) => <b className="font-semibold text-text">{words}</b>,
        channel: hasPhone ? "whatsapp" : "email",
        city: pledge.city.name,
        target: pledge.show_time.target_seats,
        deadline: pledge.pledge_deadline_at
          ? formatDay(pledge.pledge_deadline_at, pledge.city.timezone)
          : "none",
      })}
    </p>
  );
}
