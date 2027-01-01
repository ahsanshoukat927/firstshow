import { Suspense } from "react";

import { Discover, DiscoverLoading, type Search } from "@/components/fan/Discover";
import { FanNav } from "@/components/fan/FanNav";
import { FanPage } from "@/components/fan/FanPage";
import { hasSession } from "@/lib/session";

export default async function DiscoverPage({ searchParams }: { searchParams: Promise<Search> }) {
  return (
    <FanPage>
      <Suspense fallback={<DiscoverLoading />}>
        <Discover searchParams={searchParams} signedIn={await hasSession()} />
      </Suspense>
      <FanNav current="discover" />
    </FanPage>
  );
}
