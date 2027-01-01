import type { Metadata } from "next";
import { notFound, redirect } from "next/navigation";
import { getTranslations } from "next-intl/server";

import { BackLink } from "@/components/fan/BackLink";
import { CodeForm } from "@/components/fan/CodeForm";
import { FanPage } from "@/components/fan/FanPage";
import { ToastProvider } from "@/components/ui/Toast";
import { addPhone } from "@/lib/actions";
import { safeNext, signInPath } from "@/lib/next-path";
import { getContactKinds, getMe } from "@/lib/session";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("SignIn"))("titleAddPhone") };
}

/** For fans who joined by email. Offered from the account, and after pledging (MVP item 5). */
export default async function AddPhonePage({ searchParams }: PageProps<"/add-phone">) {
  const next = safeNext((await searchParams).next, "/account");
  const me = await getMe();
  if (!me) redirect(signInPath(`/add-phone?next=${encodeURIComponent(next)}`));
  if (me.phone_verified) redirect(next);
  if (!(await getContactKinds()).includes("phone")) notFound();

  const t = await getTranslations("SignIn");
  const account = await getTranslations("Account");
  return (
    <FanPage className="gap-[18px] px-5 pt-4 pb-6">
      <BackLink href={next} label={account("goBack")} />
      <main className="flex flex-1 flex-col gap-5">
        <div>
          <h1 className="font-display text-mobile-title">{t("titleAddPhone")}</h1>
          <p className="mt-2 text-body text-text-muted">{t("introAddPhone")}</p>
        </div>
        <ToastProvider>
          <CodeForm
            kinds={["phone"]}
            onCheck={addPhone}
            next={next}
            submitLabel={t("submitAddPhone")}
          />
        </ToastProvider>
      </main>
    </FanPage>
  );
}
