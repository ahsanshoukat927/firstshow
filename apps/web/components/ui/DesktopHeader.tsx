import Link from "next/link";
import { useTranslations } from "next-intl";

import { cn } from "./cn";
import { Icon } from "./Icon";
import { Logo } from "./Logo";

type HeaderLink = { label: string; href: string };

type DesktopHeaderProps = {
  homeHref: string;
  /** For example "for distributors". */
  role: string;
  items: HeaderLink[];
  /** The `href` of the section being shown. */
  currentHref?: string;
  inbox: { href: string; count: number };
  /** The organisation name, linking to Team and settings. */
  organisation: HeaderLink;
};

export function DesktopHeader(props: DesktopHeaderProps) {
  const t = useTranslations("DesktopHeader");
  const { homeHref, role, items, currentHref, inbox, organisation } = props;
  return (
    <header className="flex flex-wrap items-center gap-x-8 gap-y-3 border-b border-border bg-surface px-8 py-3.5">
      <Link href={homeHref} className="inline-flex min-h-touch-min items-center gap-2">
        <Logo />
        <span className="text-small leading-[normal] font-medium text-text-muted">{role}</span>
      </Link>
      <nav aria-label={t("label")} className="flex flex-1 flex-wrap gap-x-2 gap-y-1">
        {items.map(({ label, href }) => (
          <Link
            key={href}
            href={href}
            aria-current={href === currentHref ? "page" : undefined}
            className={cn(
              "flex min-h-touch-min items-center rounded-sm px-3.5 text-body",
              href === currentHref
                ? "bg-amber-tint font-semibold text-amber"
                : "text-text hover:text-text",
            )}
          >
            {label}
          </Link>
        ))}
      </nav>
      <Link
        href={inbox.href}
        aria-label={t("notifications", { count: inbox.count })}
        className="relative flex size-touch-min items-center justify-center rounded-pill text-text hover:text-text"
      >
        <Icon name="bell" />
        {inbox.count > 0 && (
          <span className="absolute end-1 top-1 flex h-[18px] min-w-[18px] items-center justify-center rounded-pill bg-amber px-1 text-[11px] font-bold text-on-amber">
            {inbox.count}
          </span>
        )}
      </Link>
      <Link
        href={organisation.href}
        className="flex min-h-touch-min items-center text-body text-text-muted hover:text-text-muted"
      >
        {organisation.label}
      </Link>
    </header>
  );
}
