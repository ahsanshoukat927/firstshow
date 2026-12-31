import Image from "next/image";
import Link from "next/link";
import { useTranslations } from "next-intl";

import type { City, FilmSummary } from "@/lib/api";
import { formatDay } from "@/lib/format";

import { ShowTimeProgress } from "./ShowTimeProgress";

export function FilmCard({ film, city }: { film: FilmSummary; city: City }) {
  const t = useTranslations("Film");
  const languages = useTranslations("Languages");
  const meta = [
    languages(film.language),
    ...film.genres,
    film.release_date && t("releases", { date: formatDay(film.release_date) }),
  ].filter(Boolean);

  const status = film.is_booked
    ? t("booked", { city: city.name })
    : film.closest_show_time
      ? t("notBooked", { city: city.name })
      : film.pledges_open_at
        ? t("opensOn", { date: formatDay(film.pledges_open_at, city.timezone) })
        : t("noShowTimes", { city: city.name });

  return (
    <Link
      href={`/films/${film.slug}?city=${city.slug}`}
      className="flex gap-3.5 rounded-xl border border-border bg-surface p-3 text-text hover:text-text"
    >
      <div className="relative flex h-[118px] w-[84px] shrink-0 items-center justify-center overflow-hidden rounded-sm bg-surface-raised text-caption font-normal text-text-muted">
        {film.poster_url ? (
          <Image src={film.poster_url} alt="" fill unoptimized className="object-cover" />
        ) : (
          t("poster")
        )}
      </div>
      <div className="flex min-w-0 flex-1 flex-col gap-1.5">
        <h2 className="font-display text-film-title">{film.title}</h2>
        <div className="text-small text-text-muted">{meta.join(" · ")}</div>
        <div className="text-small font-medium text-amber">{status}</div>
        {film.closest_show_time && (
          <div className="mt-auto">
            <ShowTimeProgress showTime={film.closest_show_time} timeZone={city.timezone} small />
          </div>
        )}
      </div>
    </Link>
  );
}
