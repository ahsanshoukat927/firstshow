"use client";

import { useTranslations } from "next-intl";

import { cn } from "./cn";

type SeatStepperProps = {
  value: number;
  max: number;
  onChange: (value: number) => void;
  /** Called when the fan asks for more than the maximum. */
  onLimit: () => void;
};

/** Picks 1 to `max` seats. The buttons stay focusable at the ends, to explain the limit. */
export function SeatStepper({ value, max, onChange, onLimit }: SeatStepperProps) {
  const t = useTranslations("Pledge");
  const button = (disabled: boolean) =>
    cn(
      "size-touch-min rounded-pill border bg-night text-[20px] leading-none font-medium",
      disabled ? "border-border text-text-disabled" : "cursor-pointer border-amber text-amber",
    );
  return (
    <div className="flex items-center gap-3.5">
      <button
        type="button"
        aria-label={t("fewer")}
        aria-disabled={value <= 1}
        onClick={() => value > 1 && onChange(value - 1)}
        className={button(value <= 1)}
      >
        −
      </button>
      <output className="min-w-4 text-center font-display text-[22px] font-bold">{value}</output>
      <button
        type="button"
        aria-label={t("more")}
        aria-disabled={value >= max}
        onClick={() => (value < max ? onChange(value + 1) : onLimit())}
        className={button(value >= max)}
      >
        +
      </button>
    </div>
  );
}
