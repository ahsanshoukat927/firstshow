import { useTranslations } from "next-intl";

import { cn } from "../ui/cn";

function Block({ className }: { className: string }) {
  return <div aria-hidden="true" className={cn("rounded-sm bg-skeleton", className)} />;
}

export function FilmListSkeleton() {
  const t = useTranslations("Discover");
  return (
    <div role="status" aria-label={t("loading")} className="appear-late flex flex-col gap-3">
      {[1, 2, 3].map((n) => (
        <div key={n} className="flex gap-3.5 rounded-xl border border-skeleton p-3">
          <Block className="h-[118px] w-[84px] shrink-0" />
          <div className="flex flex-1 flex-col gap-2.5">
            <Block className="h-4 w-4/5" />
            <Block className="h-3 w-3/5" />
            <Block className="h-3 w-2/3" />
            <Block className="mt-auto h-2 w-full" />
            <Block className="h-3 w-11/12" />
          </div>
        </div>
      ))}
    </div>
  );
}

export function FilmScreenSkeleton() {
  const t = useTranslations("Film");
  return (
    <div role="status" aria-label={t("loading")} className="appear-late flex flex-1 flex-col">
      <div aria-hidden="true" className="h-[190px] bg-skeleton" />
      <div className="flex flex-1 flex-col gap-3.5 p-5">
        <Block className="h-7 w-3/4" />
        <Block className="h-3.5 w-11/12" />
        <Block className="h-[106px] w-full rounded-xl" />
        <Block className="h-[150px] w-full rounded-xl" />
        <Block className="mt-auto h-button-lg w-full rounded-pill" />
        <Block className="h-button-md w-full rounded-pill" />
      </div>
    </div>
  );
}
