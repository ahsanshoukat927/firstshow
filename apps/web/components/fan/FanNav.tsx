import type { ComponentProps } from "react";

import { BottomNav } from "../ui/BottomNav";

// My films arrives with MVP item 7 and Tickets with item 12.
const hrefs = { discover: "/", myFilms: "/my-films", tickets: "/tickets" };

export function FanNav({ current }: Pick<ComponentProps<typeof BottomNav>, "current">) {
  return <BottomNav hrefs={hrefs} current={current} className="sticky bottom-0 mt-auto" />;
}
