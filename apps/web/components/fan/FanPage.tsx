import type { ReactNode } from "react";

import { cn } from "../ui/cn";

/** The phone-width column that every fan screen sits in. */
export function FanPage({ children, className }: { children: ReactNode; className?: string }) {
  return (
    <div className={cn("mx-auto flex min-h-dvh w-full max-w-phone-width flex-col", className)}>
      {children}
    </div>
  );
}
