import Link from "next/link";
import { useTranslations } from "next-intl";

import { cn } from "./cn";
import { Icon } from "./Icon";

const items = [
  { key: "discover", icon: "search" },
  { key: "myFilms", icon: "bookmark" },
  { key: "tickets", icon: "ticket" },
] as const;

type Item = (typeof items)[number]["key"];

type BottomNavProps = { hrefs: Record<Item, string>; current?: Item; className?: string };

/** The fan app's three main places. The page decides where to fix it. */
export function BottomNav({ hrefs, current, className }: BottomNavProps) {
  const t = useTranslations("BottomNav");
  return (
    <nav
      aria-label={t("label")}
      className={cn("flex border-t border-border bg-surface", className)}
    >
      {items.map(({ key, icon }) => (
        <Link
          key={key}
          href={hrefs[key]}
          // Turn back on when My films and Tickets exist: until then it only fetches 404s.
          prefetch={false}
          aria-current={key === current ? "page" : undefined}
          className={cn(
            "flex min-h-[60px] flex-1 flex-col items-center justify-center gap-1 text-caption leading-[1.5]",
            key === current
              ? "text-amber hover:text-amber"
              : "font-normal text-text-muted hover:text-text-muted",
          )}
        >
          <Icon name={icon} />
          {t(key)}
        </Link>
      ))}
    </nav>
  );
}
