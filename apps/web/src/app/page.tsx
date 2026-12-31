import { useTranslations } from "next-intl";

// Placeholder that proves the app runs. Replaced by the Main screen in MVP item 3.
export default function HomePage() {
  const t = useTranslations("App");
  return (
    <main>
      <h1>{t("name")}</h1>
    </main>
  );
}
