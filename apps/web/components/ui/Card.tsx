import type { ComponentProps } from "react";

import { cn } from "./cn";

type CardProps = ComponentProps<"div"> & {
  /** Marks the one card a fan should act on. */
  highlight?: boolean;
  /** 20px padding instead of 16px. */
  desktop?: boolean;
};

export function Card({ highlight = false, desktop = false, className, ...props }: CardProps) {
  return (
    <div
      {...props}
      className={cn(
        "rounded-xl border",
        desktop ? "p-5" : "p-4",
        highlight ? "border-amber bg-amber-tint" : "border-border bg-surface",
        className,
      )}
    />
  );
}
