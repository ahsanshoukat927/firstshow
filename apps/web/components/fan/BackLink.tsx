import Link from "next/link";

import { Icon } from "../ui/Icon";

export function BackLink({ href, label }: { href: string; label: string }) {
  return (
    <Link
      href={href}
      aria-label={label}
      className="flex size-touch-min shrink-0 items-center justify-center rounded-pill bg-surface text-text hover:text-text"
    >
      <Icon name="back" />
    </Link>
  );
}
