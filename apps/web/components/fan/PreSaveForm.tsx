"use client";

import { useTranslations } from "next-intl";
import { type SubmitEvent, useState, useTransition } from "react";

import { savePresave } from "@/lib/actions";
import type { City } from "@/lib/api";
import type { Format, Presave } from "@/lib/session";

import { Button } from "../ui/Button";
import { cn } from "../ui/cn";
import { Notice } from "../ui/Notice";

const FORMATS: Format[] = ["cinema", "streaming", "either"];

type PreSaveFormProps = {
  film: string;
  /** The city the fan was looking at. */
  cityShown: string;
  cities: City[];
  /** What the form starts with. Alerts are never ticked for the fan. */
  initial: Presave;
  /** The fan has already pre-saved this film. */
  saved: boolean;
  /** Alerts go to WhatsApp if the fan has verified a number, else to email. */
  hasPhone: boolean;
};

export function PreSaveForm({
  film,
  cityShown,
  cities,
  initial,
  saved,
  hasPhone,
}: PreSaveFormProps) {
  const t = useTranslations("PreSave");
  const [choices, setChoices] = useState(initial);
  const [failed, setFailed] = useState(false);
  const [pending, startTransition] = useTransition();

  const submit = (event: SubmitEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (pending) return;
    startTransition(async () => setFailed(Boolean(await savePresave(film, cityShown, choices))));
  };

  return (
    <form method="post" onSubmit={submit} className="flex flex-1 flex-col gap-[18px]">
      <div className="flex flex-col gap-2">
        <label htmlFor="city" className="text-body leading-[normal] font-medium">
          {t("city")}
        </label>
        <select
          id="city"
          value={choices.city}
          onChange={(event) => setChoices({ ...choices, city: event.target.value })}
          className="min-h-button-md w-full rounded-md border border-border bg-surface px-3.5 text-[16px] text-text"
        >
          {cities.map((city) => (
            <option key={city.slug} value={city.slug}>
              {city.name}
            </option>
          ))}
        </select>
      </div>
      <fieldset>
        <legend className="mb-2 text-body leading-[normal] font-medium">{t("format")}</legend>
        <div className="flex gap-2.5">
          {FORMATS.map((format) => (
            <label
              key={format}
              className={cn(
                "relative flex min-h-button-md flex-1 cursor-pointer items-center justify-center rounded-md border px-1 text-center text-[15px] leading-[1.2] font-semibold",
                "has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-amber",
                choices.format === format
                  ? "border-amber bg-amber-tint text-amber"
                  : "border-border bg-surface text-text",
              )}
            >
              <input
                type="radio"
                name="format"
                value={format}
                checked={choices.format === format}
                onChange={() => setChoices({ ...choices, format })}
                className="absolute inset-0 size-full cursor-pointer opacity-0"
              />
              {t(format)}
            </label>
          ))}
        </div>
      </fieldset>
      <label className="flex min-h-touch-min cursor-pointer items-start gap-3 text-small text-text-muted">
        <input
          type="checkbox"
          checked={choices.alerts}
          onChange={(event) => setChoices({ ...choices, alerts: event.target.checked })}
          className="mt-0.5 size-[22px] shrink-0 accent-amber"
        />
        {t(hasPhone ? "alertsPhone" : "alertsEmail")}
      </label>
      <div className="mt-auto flex flex-col gap-2.5">
        {failed && <Notice kind="danger">{t("failed")}</Notice>}
        <Button type="submit" disabled={pending}>
          {t(saved ? "save" : "submit")}
        </Button>
      </div>
    </form>
  );
}
