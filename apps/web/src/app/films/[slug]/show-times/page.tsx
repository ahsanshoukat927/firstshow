import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getTranslations } from "next-intl/server";

import { BackLink } from "@/components/fan/BackLink";
import { FanPage } from "@/components/fan/FanPage";
import { LiveRefresh } from "@/components/fan/LiveRefresh";
import { Message } from "@/components/fan/Message";
import { ShowTimePicker } from "@/components/fan/ShowTimePicker";
import { Button } from "@/components/ui/Button";
import { getFilm } from "@/lib/api";
import { filmPath } from "@/lib/next-path";

type Props = PageProps<"/films/[slug]/show-times">;

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("ShowTimes"))("list") };
}

/** FR-PLG-01 */
export default async function ShowTimesPage({ params, searchParams }: Props) {
  const [{ slug }, { city, show }] = await Promise.all([params, searchParams]);
  const film = (await getFilm(slug, typeof city === "string" ? city : undefined)) ?? notFound();
  const t = await getTranslations("ShowTimes");
  const open = film.show_times.filter((s) => s.status === "open");
  const filmHref = filmPath(film.slug, film.city.slug);
  return (
    <FanPage className="gap-4 px-5 pt-4 pb-6">
      <LiveRefresh />
      <BackLink href={filmHref} label={t("back")} />
      <main className="flex flex-1 flex-col gap-4">
        {open.length > 0 ? (
          <>
            <div>
              <h1 className="font-display text-mobile-title">
                {t("title", { city: film.city.name })}
              </h1>
              <p className="mt-1.5 text-body text-text-muted">{t("intro", { film: film.title })}</p>
            </div>
            <ShowTimePicker
              film={film.slug}
              city={film.city}
              showTimes={open}
              initial={typeof show === "string" ? show : undefined}
            />
          </>
        ) : (
          <>
            <Message
              icon="ticket"
              title={t("closedTitle")}
              text={t("closedText", { city: film.city.name })}
            />
            <Button href={filmHref}>{t("backToFilm")}</Button>
          </>
        )}
      </main>
    </FanPage>
  );
}
