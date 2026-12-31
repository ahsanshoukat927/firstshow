import { useTranslations } from "next-intl";

import { FanPage } from "@/components/fan/FanPage";
import { Message } from "@/components/fan/Message";
import { Button } from "@/components/ui/Button";
import { Logo } from "@/components/ui/Logo";

export default function NotFound() {
  const t = useTranslations("Problems");
  return (
    <FanPage className="p-5">
      <Logo />
      <main className="flex flex-1 flex-col">
        <Message icon="noTicket" title={t("notFoundTitle")} text={t("notFoundText")} />
        <Button href="/">{t("seeFilms")}</Button>
      </main>
    </FanPage>
  );
}
