import Link from "next/link";
import type { ComponentProps } from "react";

import { cn } from "./cn";

const variants = {
  primary:
    "border-transparent bg-amber font-semibold text-on-amber hover:bg-amber-hover hover:text-on-amber active:bg-amber-hover disabled:bg-amber",
  secondary: "border-border bg-surface font-medium text-text hover:text-text",
  outline: "border-text font-semibold text-text hover:text-text",
  "amber-outline": "border-amber font-semibold text-amber hover:text-amber",
  danger: "border-danger-text font-semibold text-danger-text hover:text-danger-text",
};

type StyleProps = {
  /** Only one primary button per screen. */
  variant?: keyof typeof variants;
  /** For table rows and dense dashboards. */
  small?: boolean;
};

type ButtonProps = StyleProps &
  (({ href?: undefined } & ComponentProps<"button">) | ComponentProps<typeof Link>);

/** A button for actions, or a link that looks like one when `href` is set. */
export function Button({ variant = "primary", small = false, className, ...props }: ButtonProps) {
  const classes = cn(
    "inline-flex cursor-pointer items-center justify-center gap-2 rounded-pill border leading-none",
    "disabled:cursor-not-allowed disabled:opacity-50",
    variants[variant],
    small
      ? // Looks 40px tall; the invisible ::after makes the tap target 44px.
        "relative min-h-10 px-3 text-[13px] after:absolute after:inset-x-0 after:-inset-y-[3px]"
      : cn(
          "px-5",
          variant === "primary" ? "min-h-button-lg text-[16px]" : "min-h-button-md text-[15px]",
        ),
    className,
  );
  if (props.href !== undefined) return <Link {...props} className={classes} />;
  return <button type="button" {...props} className={classes} />;
}
