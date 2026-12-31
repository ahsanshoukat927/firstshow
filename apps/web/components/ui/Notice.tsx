import type { ComponentProps } from "react";

import { cn } from "./cn";

const kinds = {
  success: "bg-success-bg text-success-text",
  info: "bg-neutral-bg text-neutral-text",
  attention: "border border-amber bg-amber-tint text-text",
  danger: "bg-danger-bg text-danger-text",
};

type NoticeProps = ComponentProps<"div"> & { kind: keyof typeof kinds };

export function Notice({ kind, className, ...props }: NoticeProps) {
  return (
    <div
      role={kind === "danger" ? "alert" : undefined}
      {...props}
      className={cn("rounded-lg px-3.5 py-3 text-body", kinds[kind], className)}
    />
  );
}
