import type { ComponentProps, ReactNode } from "react";

import { Icon } from "../ui/Icon";

type MessageProps = {
  icon: ComponentProps<typeof Icon>["name"];
  title: string;
  text: string;
  /** What the fan can do next. */
  children?: ReactNode;
};

/** A centred message for empty lists and problem screens. */
export function Message({ icon, title, text, children }: MessageProps) {
  return (
    <div className="flex flex-1 flex-col items-center justify-center gap-3.5 px-2 py-8 text-center">
      <span className="text-amber">
        <Icon name={icon} size={48} strokeWidth={1.5} />
      </span>
      <h2 className="font-display text-[24px] leading-[1.2] font-bold">{title}</h2>
      <p className="text-[15px] leading-[1.5] text-text-muted">{text}</p>
      {children}
    </div>
  );
}
