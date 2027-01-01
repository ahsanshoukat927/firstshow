import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { cache } from "react";

import { FanPage } from "@/components/fan/FanPage";
import { FilmScreen } from "@/components/fan/FilmScreen";
import { getFilm } from "@/lib/api";
import { getPresave } from "@/lib/session";

type Props = PageProps<"/films/[slug]">;

// Shared by the title and the page, so the API is asked once.
const loadFilm = cache(getFilm);

async function findFilm({ params, searchParams }: Props) {
  const [{ slug }, { city }] = await Promise.all([params, searchParams]);
  return (await loadFilm(slug, typeof city === "string" ? city : undefined)) ?? notFound();
}

export async function generateMetadata(props: Props): Promise<Metadata> {
  return { title: (await findFilm(props)).title };
}

export default async function FilmPage(props: Props) {
  const { slug } = await props.params;
  const [film, presave] = await Promise.all([findFilm(props), getPresave(slug)]);
  return (
    <FanPage>
      <FilmScreen film={film} preSaved={presave !== null} />
    </FanPage>
  );
}
