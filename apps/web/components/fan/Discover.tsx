import { useTranslations } from "next-intl";
import { type ReactNode, Suspense } from "react";

import { type City, getCities, getFilms, type Language, LANGUAGES } from "@/lib/api";

import { Logo } from "../ui/Logo";
import { CityPicker, LanguageChips } from "./DiscoverFilters";
import { FilmList } from "./FilmList";
import { Message } from "./Message";
import { FilmListSkeleton } from "./Skeletons";

export type Search = { city?: string | string[]; lang?: string | string[] };

export async function Films({ city, language }: { city: City; language?: Language }) {
  return <FilmList films={await getFilms(city.slug, language)} city={city} language={language} />;
}

export async function Discover({ searchParams }: { searchParams: Promise<Search> }) {
  const [search, cities] = await Promise.all([searchParams, getCities()]);
  // Until fans can sign in and set a home city, start with the first one.
  const city = cities.find((c) => c.slug === search.city) ?? cities[0];
  const language = LANGUAGES.find((l) => l === search.lang);
  if (!city) return <NoFilms />;

  const filters = { city: city.slug, language };
  return (
    <>
      <Header>
        <CityPicker cities={cities} {...filters} />
      </Header>
      <main className="flex flex-1 flex-col px-5 pb-5">
        <Intro />
        <div className="py-4">
          <LanguageChips {...filters} />
        </div>
        <Suspense key={`${city.slug} ${language}`} fallback={<FilmListSkeleton />}>
          <Films city={city} language={language} />
        </Suspense>
      </main>
    </>
  );
}

function Header({ children }: { children?: ReactNode }) {
  return (
    <header className="flex min-h-[76px] items-center justify-between gap-3 px-5 pt-5 pb-3">
      <Logo />
      {children}
    </header>
  );
}

function Intro() {
  const t = useTranslations("Discover");
  return (
    <div className="pt-2">
      <h1 className="font-display text-mobile-title">{t("title")}</h1>
      <p className="mt-2 text-body text-text-muted">{t("intro")}</p>
    </div>
  );
}

function NoFilms() {
  const t = useTranslations("Discover");
  return (
    <>
      <Header />
      <main className="flex flex-1 flex-col px-5 pb-5">
        <Intro />
        <Message icon="ticket" title={t("emptyTitle")} text={t("emptyText")} />
      </main>
    </>
  );
}

export function DiscoverLoading() {
  return (
    <>
      <Header />
      <main className="flex flex-1 flex-col px-5 pb-5">
        <Intro />
        <div className="h-[76px]" />
        <FilmListSkeleton />
      </main>
    </>
  );
}
