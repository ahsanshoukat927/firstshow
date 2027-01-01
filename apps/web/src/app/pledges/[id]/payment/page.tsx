import type { Metadata } from "next";
import { notFound, redirect } from "next/navigation";
import { getTranslations } from "next-intl/server";

import { BackLink } from "@/components/fan/BackLink";
import { FanPage } from "@/components/fan/FanPage";
import { PaymentForm } from "@/components/fan/PaymentForm";
import { Card } from "@/components/ui/Card";
import { formatMoney, minutesUntil } from "@/lib/format";
import { filmPath, signInPath } from "@/lib/next-path";
import { getMe, getPledge } from "@/lib/session";

type Props = PageProps<"/pledges/[id]/payment">;

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Payment"))("title"), robots: { index: false } };
}

/** FR-PAY-01. Saves a card; nothing is charged. */
export default async function PaymentPage({ params, searchParams }: Props) {
  const [{ id }, { failed }] = await Promise.all([params, searchParams]);
  // The API only takes ids of this form.
  if (!/^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(id)) notFound();
  if (!(await getMe())) redirect(signInPath(`/pledges/${id}/payment`));
  const pledge = (await getPledge(id)) ?? notFound();
  if (pledge.status !== "pending_card" || pledge.show_time.status !== "open") {
    redirect(`/pledges/${id}`);
  }

  const t = await getTranslations("Payment");
  const { city, seats, show_time: show } = pledge;
  const back = filmPath(pledge.film_slug, city.slug, { page: "pledge", show: show.id });
  return (
    <FanPage className="gap-4 px-5 pt-4 pb-6">
      <div className="flex items-center gap-3">
        <BackLink href={back} label={t("back")} />
        <h1 className="font-display text-card-title">{t("title")}</h1>
      </div>
      <main className="flex flex-1 flex-col gap-4">
        <Card className="flex items-center justify-between gap-3 text-body">
          <div>
            <div className="font-semibold">{t("summary", { seats, city: city.name })}</div>
            <div className="mt-0.5 text-small text-text-muted">{pledge.film_title}</div>
          </div>
          <div className="text-end">
            <div className="text-caption font-normal text-text-muted">{t("onlyIfBooked")}</div>
            <div className="text-body-lg">
              {formatMoney(seats * (show.ticket_price_minor + show.booking_fee_minor), show.currency)}
            </div>
          </div>
        </Card>
        {pledge.card_due_at && (
          <p className="text-small font-semibold text-amber">
            {t("minutesLeft", { minutes: minutesUntil(pledge.card_due_at) })}
          </p>
        )}
        <PaymentForm
          pledge={pledge.id}
          currency={show.currency}
          savedCard={pledge.reusable_card}
          notConfirmed={failed === "1"}
        />
      </main>
    </FanPage>
  );
}
