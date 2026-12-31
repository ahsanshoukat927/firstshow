"use client";

import { useTranslations } from "next-intl";
import { useState } from "react";

import { Icon } from "../ui/Icon";

/** Loads nothing from YouTube until the fan presses play. */
export function Trailer({ videoId }: { videoId: string | null }) {
  const t = useTranslations("Film");
  const [playing, setPlaying] = useState(false);

  if (videoId && playing) {
    return (
      <iframe
        title={t("trailer")}
        src={`https://www.youtube-nocookie.com/embed/${videoId}?autoplay=1&playsinline=1`}
        allow="autoplay; encrypted-media; fullscreen; picture-in-picture"
        className="size-full"
      />
    );
  }
  return (
    <>
      {videoId && (
        <button
          type="button"
          aria-label={t("playTrailer")}
          onClick={() => setPlaying(true)}
          className="flex size-16 cursor-pointer items-center justify-center rounded-pill bg-amber text-on-amber hover:bg-amber-hover"
        >
          <Icon name="play" size={24} />
        </button>
      )}
      <div className="absolute start-4 bottom-3 text-caption font-normal text-text-muted">
        {t(videoId ? "trailerCaption" : "noTrailer")}
      </div>
    </>
  );
}
