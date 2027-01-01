import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";
import { getTranslations } from "next-intl/server";

import { CodeForm } from "@/components/fan/CodeForm";
import { FanPage } from "@/components/fan/FanPage";
import { Logo } from "@/components/ui/Logo";
import { ToastProvider } from "@/components/ui/Toast";
import { signIn } from "@/lib/actions";
import { safeNext } from "@/lib/next-path";
import { getContactKinds, getMe } from "@/lib/session";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("SignIn"))("submit") };
}

export default async function SignInPage({ searchParams }: PageProps<"/sign-in">) {
  const next = safeNext((await searchParams).next);
  if (await getMe()) redirect(next);

  const [t, kinds] = await Promise.all([getTranslations("SignIn"), getContactKinds()]);
  // Fans sent here from a film may not have an account yet.
  const reason = next.match(/^\/films\/[^/]+\/(pre-save|pledge)(\?|$)/)?.[1];
  const intro = kinds.length > 1 ? "introBoth" : kinds[0] === "phone" ? "introPhone" : "introEmail";
  return (
    <FanPage className="px-5 pt-7 pb-6">
      <Logo />
      <main className="mt-11 flex flex-1 flex-col gap-5">
        <div>
          <h1 className="font-display text-mobile-title">
            {t(reason ? (reason === "pledge" ? "titlePledge" : "titlePreSave") : "title")}
          </h1>
          <p className="mt-2 text-body text-text-muted">{t(reason ? "introNew" : intro)}</p>
        </div>
        <ToastProvider>
          <CodeForm kinds={kinds} onCheck={signIn} next={next} submitLabel={t("submit")} />
        </ToastProvider>
        <p className="mt-auto text-center text-body text-text-muted">
          {t.rich("browse", {
            films: (words) => (
              <Link href="/" className="inline-flex min-h-touch-min items-center underline">
                {words}
              </Link>
            ),
          })}
        </p>
      </main>
    </FanPage>
  );
}
