import { useTranslations } from "next-intl";

import type { City, FilmSummary, Language } from "@/lib/api";

import { Button } from "../ui/Button";
import { Message } from "./Message";
import { FilmCard } from "./FilmCard";

type FilmListProps = { films: FilmSummary[]; city: City; language?: Language };

export function FilmList({ films, city, language }: FilmListProps) {
  const t = useTranslations("Discover");
  const languages = useTranslations("Languages");

  if (films.length === 0) {
    if (!language) return <Message icon="ticket" title={t("emptyTitle")} text={t("emptyText")} />;
    return (
      <Message
        icon="ticket"
        title={t("emptyLanguageTitle", { language: languages(language), city: city.name })}
        text={t("emptyLanguageText", { city: city.name })}
      >
        <Button variant="outline" href={`/?city=${city.slug}`}>
          {t("showAll", { city: city.name })}
        </Button>
      </Message>
    );
  }
  return (
    <ul aria-label={t("films")} className="flex flex-col gap-3">
      {films.map((film) => (
        <li key={film.slug}>
          <FilmCard film={film} city={city} />
        </li>
      ))}
    </ul>
  );
}
