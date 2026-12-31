import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { getTranslations } from "next-intl/server";

import { BackLink } from "@/components/fan/BackLink";
import { FanPage } from "@/components/fan/FanPage";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { signOut } from "@/lib/actions";
import { signInPath } from "@/lib/next-path";
import { getContactKinds, getMe } from "@/lib/session";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Account"))("title") };
}

/** Only what sign-in needs for now. The rest of the account design comes later. */
export default async function AccountPage() {
  const me = await getMe();
  if (!me) redirect(signInPath("/account"));

  const [t, kinds] = await Promise.all([getTranslations("Account"), getContactKinds()]);
  return (
    <FanPage className="gap-[18px] px-5 pt-4 pb-6">
      <div className="flex items-center gap-3">
        <BackLink href="/" label={t("back")} />
        <h1 className="font-display text-[22px] leading-[1.2] font-bold">{t("title")}</h1>
      </div>
      <main className="flex flex-1 flex-col gap-3">
        <Card className="flex flex-col gap-3">
          {me.phone_last3 && (
            <Detail label={t("phone")} value={t("phoneEnding", { digits: me.phone_last3 })} />
          )}
          {me.email && <Detail label={t("email")} value={me.email} />}
        </Card>
        {!me.phone_verified && kinds.includes("phone") && (
          <Card className="flex flex-col gap-3">
            <p className="text-body text-text-muted">{t("addPhoneText")}</p>
            <Button variant="outline" href="/add-phone">
              {t("addPhone")}
            </Button>
          </Card>
        )}
        <form action={signOut} className="mt-auto">
          <Button type="submit" variant="secondary" className="w-full font-semibold">
            {t("signOut")}
          </Button>
        </form>
      </main>
    </FanPage>
  );
}

function Detail({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <div className="text-small text-text-muted">{label}</div>
      <div className="text-body font-medium break-words">{value}</div>
    </div>
  );
}
