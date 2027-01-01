import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getTranslations } from "next-intl/server";
import { cache } from "react";

import { FanPage } from "@/components/fan/FanPage";
import { FilmScreen } from "@/components/fan/FilmScreen";
import { getFilm } from "@/lib/api";
import { filmPath } from "@/lib/next-path";
import { getPresave } from "@/lib/session";
import { previewText, sharedShowTime } from "@/lib/share";

type Props = PageProps<"/films/[slug]">;

// Shared by the title and the page, so the API is asked once.
const loadFilm = cache(getFilm);

/** The film, and the show time in the link if it has one. */
async function findFilm({ params, searchParams }: Props) {
  const [{ slug }, { city, show }] = await Promise.all([params, searchParams]);
  const film =
    (await loadFilm(slug, typeof city === "string" ? city : undefined)) ?? notFound();
  return { film, shared: film.show_times.find((s) => s.id === show)?.id };
}

export async function generateMetadata(props: Props): Promise<Metadata> {
  const [{ film, shared }, t] = await Promise.all([findFilm(props), getTranslations("Share")]);
  const show = sharedShowTime(film, shared);
  const { title, description } = previewText(t, film, show);
  const image = filmPath(film.slug, film.city.slug, { page: "share-image", show: show?.id });
  return {
    title: film.title,
    description,
    openGraph: {
      title,
      description,
      url: filmPath(film.slug, film.city.slug, { show: shared }),
      // The count makes a new address when it changes, so apps fetch the new picture.
      images: [
        { url: `${image}&seats=${show?.seats_pledged ?? 0}`, width: 1200, height: 630, alt: title },
      ],
    },
    twitter: { card: "summary_large_image" },
  };
}

export default async function FilmPage(props: Props) {
  const { slug } = await props.params;
  const [{ film, shared }, presave] = await Promise.all([findFilm(props), getPresave(slug)]);
  return (
    <FanPage>
      <FilmScreen
        film={{ ...film, closest_show_time: sharedShowTime(film, shared) }}
        preSaved={presave !== null}
        sharedShow={shared}
      />
    </FanPage>
  );
}
