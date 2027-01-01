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

export default async function PledgePage({ params }: PageProps<"/pledges/[id]">) {
  const { id } = await params;
  // The API only takes ids of this form.
  if (!/^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(id)) notFound();
  const me = await getMe();
  if (!me) redirect(signInPath(`/pledges/${id}`));
  const [pledge, kinds] = await Promise.all([getPledge(id), getContactKinds()]);
  if (!pledge) notFound();
  return (
    <FanPage className="px-5 pt-7 pb-6">
      <LiveRefresh />
      <PledgeScreen
        pledge={pledge}
        hasPhone={me.phone_verified}
        canAddPhone={!me.phone_verified && kinds.includes("phone")}
      />
    </FanPage>
  );
}
