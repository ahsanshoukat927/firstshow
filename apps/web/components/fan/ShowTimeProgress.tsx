import { useTranslations } from "next-intl";

import type { ShowTime } from "@/lib/api";
import { formatShowTime } from "@/lib/format";

import { ProgressBar } from "../ui/ProgressBar";

type ShowTimeProgressProps = {
  showTime: ShowTime;
  timeZone: string;
  /** For lists. */
  small?: boolean;
};

/** A progress bar and "Sat 8 Mar, 7:30 pm · 93 of 150 seats · 41 fans". */
export function ShowTimeProgress({ showTime, timeZone, small = false }: ShowTimeProgressProps) {
  const t = useTranslations("Film");
  const when = formatShowTime(showTime.starts_at, timeZone);
  return (
    <div>
      <ProgressBar
        label={t("progressLabel", { when })}
        value={showTime.seats_pledged}
        max={showTime.target_seats}
        small={small}
      />
      <div
        className={
          small
            ? "mt-1.5 text-caption leading-[1.5] font-normal text-text-muted"
            : "mt-2.5 text-body"
        }
      >
        {t.rich("progress", {
          when,
          time: (chunks) => <span className="whitespace-nowrap">{chunks}</span>,
          fan: (chunks) => <span className="whitespace-nowrap">{chunks}</span>,
          seats: (chunks) =>
            small ? chunks : <b className="font-semibold text-amber">{chunks}</b>,
          pledged: showTime.seats_pledged,
          target: showTime.target_seats,
          fans: showTime.fan_count,
        })}
      </div>
    </div>
  );
}
