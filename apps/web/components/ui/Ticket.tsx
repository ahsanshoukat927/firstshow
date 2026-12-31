import { useTranslations } from "next-intl";
import type { ReactNode } from "react";

type TicketProps = {
  filmTitle: string;
  date: string;
  time: string;
  cinema: string;
  /** For example "2 · Screen 4". */
  seats: string;
  /** The QR code, at least 132px wide. */
  qr: ReactNode;
  /** One line telling the fan what to do with the code. */
  instruction: string;
};

export function Ticket({ filmTitle, qr, instruction, ...details }: TicketProps) {
  const t = useTranslations("Ticket");
  return (
    <div className="overflow-hidden rounded-2xl bg-paper text-paper-ink">
      <div className="flex flex-col gap-3.5 p-5">
        <div className="font-display text-[22px] leading-[1.15] font-bold">{filmTitle}</div>
        <dl className="grid grid-cols-2 gap-3.5">
          {(["date", "time", "cinema", "seats"] as const).map((key) => (
            <div key={key}>
              <dt className="text-caption leading-[1.5] font-normal text-paper-muted">{t(key)}</dt>
              <dd className="mt-0.5 text-[15px] leading-[1.5] font-semibold">{details[key]}</dd>
            </div>
          ))}
        </dl>
      </div>
      <div className="flex flex-col items-center gap-3 border-t-2 border-dashed border-paper-rule p-5 text-center text-small text-paper-muted">
        {qr}
        <div>{instruction}</div>
      </div>
    </div>
  );
}
