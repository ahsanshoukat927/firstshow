"use client";

import { useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import { startTransition, useOptimistic } from "react";

import { type City, type Language, LANGUAGES } from "@/lib/api";

import { Chip } from "../ui/Chip";
import { Icon } from "../ui/Icon";

type Filters = { city: string; language?: Language };

function useFilters(current: Filters) {
  const router = useRouter();
  // Shows the choice at once, while its films load.
  const [filters, setFilters] = useOptimistic(current);
  const change = (changes: Partial<Filters>) => {
    const next = { ...filters, ...changes };
    const query = new URLSearchParams({ city: next.city });
    if (next.language) query.set("lang", next.language);
    startTransition(() => {
      setFilters(next);
      router.push(`/?${query}`, { scroll: false });
    });
  };
  return [filters, change] as const;
}

export function CityPicker({ cities, ...current }: Filters & { cities: City[] }) {
  const t = useTranslations("Discover");
  const [filters, change] = useFilters(current);
  return (
    <label className="relative inline-flex items-center">
      <span className="pointer-events-none absolute start-3.5 text-amber">
        <Icon name="pin" size={16} />
      </span>
      <select
        aria-label={t("city")}
        value={filters.city}
        onChange={(event) => change({ city: event.target.value })}
        className="min-h-touch-min cursor-pointer appearance-none rounded-pill border border-border bg-surface ps-9 pe-3.5 text-body font-medium text-text"
      >
        {cities.map((city) => (
          <option key={city.slug} value={city.slug}>
            {city.name}
          </option>
        ))}
      </select>
    </label>
  );
}

export function LanguageChips(current: Filters) {
  const t = useTranslations("Discover");
  const languages = useTranslations("Languages");
  const [filters, change] = useFilters(current);
  return (
    <div role="group" aria-label={t("languages")} className="flex flex-wrap gap-2">
      {[undefined, ...LANGUAGES].map((language) => (
        <Chip
          key={language ?? "all"}
          pressed={filters.language === language}
          onClick={() => change({ language })}
        >
          {languages(language ?? "all")}
        </Chip>
      ))}
    </div>
  );
}
