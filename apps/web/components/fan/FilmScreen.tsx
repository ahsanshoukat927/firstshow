import Link from "next/link";
import { useTranslations } from "next-intl";

import type { FilmDetail } from "@/lib/api";
import { daysUntil, formatDay, youTubeId } from "@/lib/format";
import { filmPath } from "@/lib/next-path";

import { Button } from "../ui/Button";
import { Card } from "../ui/Card";
import { Icon } from "../ui/Icon";
import { Notice } from "../ui/Notice";
import { ShowTimeProgress } from "./ShowTimeProgress";
import { Trailer } from "./Trailer";

type FilmScreenProps = {
  film: FilmDetail;
  preSaved?: boolean;
  /** The show time in a shared link, so friends pledge for the same one. */
  sharedShow?: string;
};

export function FilmScreen({ film, preSaved = false, sharedShow }: FilmScreenProps) {
  const t = useTranslations("Film");
  const languages = useTranslations("Languages");
  const countries = useTranslations("Countries");
  const { city, demand, closest_show_time: closest } = film;
  const country = countries.has(city.country_code as "GB")
    ? countries(city.country_code as "GB")
    : city.country_code;
  const canPledge = closest?.status === "open";
  const nextBooked = film.show_times.find((s) => s.status === "booked");

  const meta = [
    languages(film.language),
    ...film.genres,
    film.runtime_minutes &&
      t("runtime", {
        hours: Math.floor(film.runtime_minutes / 60),
        minutes: film.runtime_minutes % 60,
      }),
    film.release_date && t("releases", { date: formatDay(film.release_date) }),
  ].filter(Boolean);

  return (
    <>
      <div className="relative flex h-[190px] shrink-0 items-center justify-center bg-surface-raised">
        <Trailer videoId={youTubeId(film.trailer_url)} />
        <Link
          href={`/?city=${city.slug}`}
          aria-label={t("back")}
          className="absolute start-4 top-4 flex size-touch-min items-center justify-center rounded-pill bg-night text-text hover:text-text"
        >
          <Icon name="back" />
        </Link>
      </div>
      <main className="flex flex-1 flex-col gap-3.5 px-5 pt-[18px] pb-5">
        <div>
          <h1 className="font-display text-mobile-title">{film.title}</h1>
          <div className="mt-1.5 text-body text-text-muted">{meta.join(" · ")}</div>
        </div>

        <Card className="flex items-center gap-3.5">
          <div className="flex size-[76px] shrink-0 flex-col items-center justify-center rounded-2xl bg-amber text-center text-on-amber">
            <div className="font-display text-[20px] leading-none font-bold">
              {demand.verified_fans.toLocaleString("en-GB")}
            </div>
            <div className="mt-1 text-[11px] leading-[1.2] font-semibold">
              {t("demandUnit", { count: demand.verified_fans })}
            </div>
          </div>
          <div className="min-w-0 flex-1">
            <h2 className="font-display text-film-title">{t("demandTitle")}</h2>
            <p className="mt-1 text-small text-text-muted">
              {t("demandText", { cities: demand.cities, country })}
            </p>
          </div>
        </Card>

        {nextBooked && (
          <Notice kind="success">
            {t("bookedNotice", { city: city.name, target: nextBooked.target_seats })}
          </Notice>
        )}

        {closest && (
          <Card highlight={canPledge}>
            {canPledge && (
              <div className="mb-3 flex items-baseline justify-between gap-3">
                <h2 className="font-display text-[17px] leading-[1.3] font-bold">
                  {t("bringIt", { city: city.name })}
                </h2>
                {film.pledge_deadline_at && (
                  <div className="shrink-0 text-small text-amber-tint-text">
                    {t("daysLeft", { days: daysUntil(film.pledge_deadline_at) })}
                  </div>
                )}
              </div>
            )}
            <ShowTimeProgress showTime={closest} timeZone={city.timezone} />
            {canPledge && (
              <div className="mt-1 text-small text-amber-tint-text">
                {t("seatsToGo", {
                  seats: Math.max(0, closest.target_seats - closest.seats_pledged),
                })}
                <p className="mt-2">{t("promise")}</p>
              </div>
            )}
          </Card>
        )}

        {!closest && (
          <Notice kind="info">
            {film.pledges_open_at
              ? t("opensNotice", {
                  city: city.name,
                  date: formatDay(film.pledges_open_at, city.timezone),
                })
              : t("closedNotice", { city: city.name })}
          </Notice>
        )}

        <div className="flex items-center gap-2 text-small text-text-muted">
          <span className="text-success-icon">
            <Icon name="check" size={16} />
          </span>
          {t("approved", { country })}
        </div>

        <div className="mt-auto flex flex-col gap-2.5">
          {preSaved && <Notice kind="success">{t("preSaved")}</Notice>}
          {canPledge && (
            <Button
              href={filmPath(film.slug, city.slug, { page: "show-times", show: sharedShow })}
              prefetch={false}
            >
              {t("pledge")}
            </Button>
          )}
          <Button
            variant="outline"
            href={`/films/${film.slug}/pre-save?city=${city.slug}`}
            prefetch={false}
          >
            {t(preSaved ? "changePreSave" : "preSave")}
          </Button>
        </div>
      </main>
    </>
  );
}
