"use client";

import { useTranslations } from "next-intl";

import { FanPage } from "@/components/fan/FanPage";
import { Message } from "@/components/fan/Message";
import { Button } from "@/components/ui/Button";
import { Logo } from "@/components/ui/Logo";

export default function ErrorScreen({ error, retry }: { error: unknown; retry: () => void }) {
  const t = useTranslations("Problems");
  // Next.js writes the same code to the server log next to the real error.
  const code = error instanceof Error && "digest" in error ? String(error.digest) : null;
  return (
    <FanPage className="p-5">
      <Logo />
      <main className="flex flex-1 flex-col gap-2.5">
        <Message icon="alert" title={t("errorTitle")} text={t("errorText")} />
        <Button onClick={retry}>{t("tryAgain")}</Button>
        {code && (
          <div className="text-center text-caption font-normal text-text-muted">
            {t("reference", { code })}
          </div>
        )}
      </main>
    </FanPage>
  );
}
