import { type ComponentProps, useId } from "react";

import { cn } from "./cn";

type InputProps = ComponentProps<"input"> & {
  label: string;
  hint?: string;
  /** How to fix the problem. Replaces the hint and marks the field invalid. */
  error?: string;
};

export function Input({ label, hint, error, id, className, ...props }: InputProps) {
  const generatedId = useId();
  const inputId = id ?? generatedId;
  const message = error ?? hint;
  const messageId = `${inputId}-message`;
  return (
    <div className={cn("flex flex-col gap-1.5", className)}>
      <label htmlFor={inputId} className="text-body leading-[normal] font-medium">
        {label}
      </label>
      <input
        {...props}
        id={inputId}
        aria-invalid={error ? true : undefined}
        aria-describedby={message ? messageId : undefined}
        className={cn(
          "min-h-button-md w-full rounded-md border bg-surface px-3.5 text-[16px] leading-[normal] text-text placeholder:text-text-muted",
          error ? "border-danger-text" : "border-border",
        )}
      />
      {message && (
        <div
          id={messageId}
          className={cn(
            "text-caption leading-[1.5] font-normal",
            error ? "text-danger-text" : "text-text-muted",
          )}
        >
          {message}
        </div>
      )}
    </div>
  );
}
