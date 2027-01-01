import type { Metadata } from "next";
import { notFound, redirect } from "next/navigation";
import { getTranslations } from "next-intl/server";

import { BackLink } from "@/components/fan/BackLink";
import { FanPage } from "@/components/fan/FanPage";
import { PledgeForm } from "@/components/fan/PledgeForm";
import { ToastProvider } from "@/components/ui/Toast";
import { getFilm } from "@/lib/api";
import { formatShowTime } from "@/lib/format";
import { filmPath, signInPath } from "@/lib/next-path";
import { getMe, getMyPledge } from "@/lib/session";

type Props = PageProps<"/films/[slug]/pledge">;

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Pledge"))("howTitle") };
}

/** FR-PLG-02 */
export default async function PledgePage({ params, searchParams }: Props) {
  const [{ slug }, { city, show }] = await Promise.all([params, searchParams]);
  const [found, me] = await Promise.all([
    getFilm(slug, typeof city === "string" ? city : undefined),
    getMe(),
  ]);
  const film = found ?? notFound();
  const showTime = film.show_times.find((s) => s.id === show);
  const paths = (page: string) =>
    filmPath(film.slug, film.city.slug, { page, show: showTime?.id });
  if (!showTime) redirect(paths("show-times"));
  if (!me) redirect(signInPath(paths("pledge")));

  const mine = await getMyPledge(showTime.id);
  if (mine?.status === "active") redirect(`/pledges/${mine.id}`);
  if (showTime.status !== "open") redirect(paths("show-times"));

  const t = await getTranslations("Pledge");
  return (
    <FanPage className="gap-4 px-5 pt-4 pb-6">
      <BackLink href={paths("show-times")} label={t("back")} />
      <main className="flex flex-1 flex-col gap-4">
        <div>
          <h1 className="font-display text-mobile-title">{t("title", { city: film.city.name })}</h1>
          <p className="mt-2 text-body text-text-muted">
            {t("intro", {
              film: film.title,
              when: formatShowTime(showTime.starts_at, film.city.timezone),
              cinema: showTime.cinema,
              target: showTime.target_seats,
            })}
          </p>
        </div>
        <ToastProvider>
          <PledgeForm
            film={film.slug}
            city={film.city}
            showTime={showTime}
            deadline={film.pledge_deadline_at}
            initialSeats={mine?.seats ?? 2}
          />
        </ToastProvider>
      </main>
    </FanPage>
  );
}
