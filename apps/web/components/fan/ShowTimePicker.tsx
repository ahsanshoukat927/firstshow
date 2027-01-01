"use client";

import { useTranslations } from "next-intl";
import { useState } from "react";

import type { City, ShowTime } from "@/lib/api";
import { formatShowTime } from "@/lib/format";
import { filmPath } from "@/lib/next-path";

import { Button } from "../ui/Button";
import { cn } from "../ui/cn";
import { ProgressBar } from "../ui/ProgressBar";

type ShowTimePickerProps = {
  film: string;
  city: City;
  /** Only the ones taking pledges. */
  showTimes: ShowTime[];
  /** From a shared link. */
  initial?: string;
};

export function ShowTimePicker({ film, city, showTimes, initial }: ShowTimePickerProps) {
  const t = useTranslations("ShowTimes");
  const filmText = useTranslations("Film");
  const [picked, setPicked] = useState(initial);
  const [warned, setWarned] = useState(false);
  const chosen = showTimes.find((show) => show.id === picked);
  const when = (show: ShowTime) => formatShowTime(show.starts_at, city.timezone);
  const targetsDiffer = new Set(showTimes.map((show) => show.target_seats)).size > 1;

  return (
    <>
      <div role="group" aria-label={t("list")} className="flex flex-col gap-2.5">
        {showTimes.map((show) => (
          <button
            key={show.id}
            type="button"
            aria-pressed={show === chosen}
            onClick={() => setPicked(show.id)}
            className={cn(
              "flex cursor-pointer flex-col gap-2 rounded-xl border p-3.5 text-start text-body",
              show === chosen ? "border-amber bg-amber-tint" : "border-border bg-surface",
            )}
          >
            <span className="flex w-full items-baseline justify-between gap-2.5">
              <span className="text-[15px] font-semibold whitespace-nowrap">{when(show)}</span>
              <span className="text-end text-caption font-normal text-text-muted">
                {show.cinema}
              </span>
            </span>
            <span className="block w-full">
              <ProgressBar
                small
                label={filmText("progressLabel", { when: when(show) })}
                value={show.seats_pledged}
                max={show.target_seats}
              />
            </span>
            <span className="flex w-full justify-between gap-2.5 text-small">
              <span>
                {t.rich("pledged", {
                  b: (words) => <b className="font-semibold text-amber">{words}</b>,
                  pledged: show.seats_pledged,
                  target: show.target_seats,
                })}
              </span>
              <span className="text-text-muted">{t("fans", { fans: show.fan_count })}</span>
            </span>
          </button>
        ))}
      </div>
      {targetsDiffer && (
        <p className="rounded-lg border border-border bg-surface px-3.5 py-3 text-small text-text-muted">
          {t.rich("why", { b: (words) => <b className="font-semibold text-text">{words}</b> })}
        </p>
      )}
      <div className="mt-auto flex flex-col gap-2">
        {warned && !chosen && (
          <div role="alert" className="text-small text-danger-text">
            {t("pickFirst")}
          </div>
        )}
        {chosen ? (
          <Button
            href={filmPath(film, city.slug, { page: "pledge", show: chosen.id })}
            prefetch={false}
          >
            {t("pledgeFor", { when: when(chosen) })}
          </Button>
        ) : (
          <Button onClick={() => setWarned(true)}>{t("continue")}</Button>
        )}
      </div>
    </>
  );
}
