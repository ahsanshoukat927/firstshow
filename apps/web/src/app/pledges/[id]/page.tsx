import type { Metadata } from "next";
import { notFound, redirect } from "next/navigation";
import { getTranslations } from "next-intl/server";

import { FanPage } from "@/components/fan/FanPage";
import { LiveRefresh } from "@/components/fan/LiveRefresh";
import { PledgeScreen } from "@/components/fan/PledgeScreen";
import { signInPath } from "@/lib/next-path";
import { getContactKinds, getMe, getPledge } from "@/lib/session";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("MyPledge"))("pageTitle"), robots: { index: false } };
}

export default async function PledgePage({ params, searchParams }: PageProps<"/pledges/[id]">) {
  const [{ id }, query] = await Promise.all([params, searchParams]);
  // The API only takes ids of this form.
  if (!/^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(id)) notFound();
  const me = await getMe();
  if (!me) redirect(signInPath(`/pledges/${id}`));
  // Back from a bank's own page. This also takes Stripe's values out of the address.
  if (query.redirect_status === "succeeded") redirect(`/pledges/${id}?saving=1`);
  if (query.redirect_status) redirect(`/pledges/${id}/payment?failed=1`);
  const [pledge, kinds] = await Promise.all([getPledge(id), getContactKinds()]);
  if (!pledge) notFound();
  const saving = query.saving === "1" && pledge.status === "pending_card";
  return (
    <FanPage className="px-5 pt-7 pb-6">
      <LiveRefresh everyMs={saving ? 2_000 : undefined} />
      <PledgeScreen
        pledge={pledge}
        hasPhone={me.phone_verified}
        saving={saving}
        canAddPhone={!me.phone_verified && kinds.includes("phone")}
      />
    </FanPage>
  );
}
