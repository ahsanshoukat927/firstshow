import type { ComponentProps } from "react";

import { cn } from "./cn";

type ChipProps = ComponentProps<"button"> & { pressed: boolean };

export function Chip({ pressed, className, ...props }: ChipProps) {
  return (
    <button
      type="button"
      {...props}
      aria-pressed={pressed}
      className={cn(
        "min-h-touch-min cursor-pointer rounded-pill border px-4 text-body leading-[normal]",
        pressed
          ? "border-amber bg-amber-tint font-semibold text-amber"
          : "border-border font-medium text-text",
        className,
      )}
    />
  );
}
