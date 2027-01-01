import type { Metadata } from "next";
import { notFound, redirect } from "next/navigation";
import { getTranslations } from "next-intl/server";
import { cache } from "react";

import { BackLink } from "@/components/fan/BackLink";
import { FanPage } from "@/components/fan/FanPage";
import { PreSaveForm } from "@/components/fan/PreSaveForm";
import { getCities, getFilm } from "@/lib/api";
import { signInPath } from "@/lib/next-path";
import { getMe, getPresave } from "@/lib/session";

type Props = PageProps<"/films/[slug]/pre-save">;

const loadFilm = cache(getFilm);

async function findFilm({ params, searchParams }: Props) {
  const [{ slug }, { city }] = await Promise.all([params, searchParams]);
  return (await loadFilm(slug, typeof city === "string" ? city : undefined)) ?? notFound();
}

export async function generateMetadata(props: Props): Promise<Metadata> {
  const [film, t] = await Promise.all([findFilm(props), getTranslations("PreSave")]);
  return { title: t("title", { film: film.title }) };
}

export default async function PreSavePage(props: Props) {
  const [film, me] = await Promise.all([findFilm(props), getMe()]);
  const filmPath = `/films/${film.slug}`;
  if (!me) redirect(signInPath(`${filmPath}/pre-save?city=${film.city.slug}`));

  const [t, cities, presave] = await Promise.all([
    getTranslations("PreSave"),
    getCities(),
    getPresave(film.slug),
  ]);
  return (
    <FanPage className="gap-[18px] px-5 pt-4 pb-6">
      <BackLink href={`${filmPath}?city=${film.city.slug}`} label={t("back")} />
      <main className="flex flex-1 flex-col gap-[18px]">
        <div>
          <h1 className="font-display text-mobile-title">{t("title", { film: film.title })}</h1>
          <p className="mt-2 text-body text-text-muted">{t("intro")}</p>
        </div>
        <PreSaveForm
          film={film.slug}
          cityShown={film.city.slug}
          cities={cities}
          initial={presave ?? { city: film.city.slug, format: "cinema", alerts: false }}
          saved={presave !== null}
          hasPhone={me.phone_verified}
        />
      </main>
    </FanPage>
  );
}
