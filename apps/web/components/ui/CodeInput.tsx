"use client";

import { useId } from "react";

import { cn } from "./cn";

type CodeInputProps = {
  label: string;
  value: string;
  onChange: (value: string) => void;
  /** Said by screen readers after the label. */
  describedBy?: string;
  error?: string;
  length?: number;
  autoFocus?: boolean;
};

/** One real input drawn as separate boxes, so paste, autofill and screen readers just work. */
export function CodeInput({
  label,
  value,
  onChange,
  describedBy,
  error,
  length = 6,
  autoFocus,
}: CodeInputProps) {
  const id = useId();
  const active = Math.min(value.length, length - 1);
  return (
    <div className="flex flex-col gap-2">
      <label htmlFor={id} className="text-body leading-[normal] font-medium">
        {label}
      </label>
      <div className="group relative" dir="ltr">
        <input
          id={id}
          type="text"
          inputMode="numeric"
          autoComplete="one-time-code"
          autoFocus={autoFocus}
          required
          value={value}
          onChange={(event) => onChange(event.target.value.replace(/\D/g, "").slice(0, length))}
          aria-invalid={error ? true : undefined}
          aria-describedby={cn(error && `${id}-error`, describedBy) || undefined}
          className="absolute inset-0 size-full cursor-text text-[16px] opacity-0"
        />
        <div aria-hidden="true" className="pointer-events-none flex gap-2">
          {Array.from({ length }, (_, i) => (
            <span
              key={i}
              className={cn(
                "flex h-14 max-w-14 flex-1 items-center justify-center rounded-md border bg-surface font-display text-[22px] font-semibold",
                error ? "border-danger-text" : i === active ? "border-amber" : "border-border",
                i === active && "group-focus-within:outline-2 group-focus-within:outline-amber",
              )}
            >
              {value[i]}
            </span>
          ))}
        </div>
      </div>
      {error && (
        <div id={`${id}-error`} role="alert" className="text-small text-danger-text">
          {error}
        </div>
      )}
    </div>
  );
}
