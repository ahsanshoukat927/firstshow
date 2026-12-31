import { Suspense } from "react";

import { Discover, DiscoverLoading, type Search } from "@/components/fan/Discover";
import { FanNav } from "@/components/fan/FanNav";
import { FanPage } from "@/components/fan/FanPage";

export default function DiscoverPage({ searchParams }: { searchParams: Promise<Search> }) {
  return (
    <FanPage>
      <Suspense fallback={<DiscoverLoading />}>
        <Discover searchParams={searchParams} />
      </Suspense>
      <FanNav current="discover" />
    </FanPage>
  );
}
