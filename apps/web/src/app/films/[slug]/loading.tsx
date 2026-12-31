import { FanPage } from "@/components/fan/FanPage";
import { FilmScreenSkeleton } from "@/components/fan/Skeletons";

export default function Loading() {
  return (
    <FanPage>
      <FilmScreenSkeleton />
    </FanPage>
  );
}
