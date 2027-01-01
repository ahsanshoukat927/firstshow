import type { FilmDetail, ShowTime } from "./api";

/** Where the site is reached, for links that leave it. */
export const SITE_URL = process.env.SITE_URL || "http://localhost:3000";

/** The "Share" messages. */
type Translate = (
  key: "title" | "bookedTitle" | "needed" | "noShow" | "booked",
  values?: Record<string, string | number>,
) => string;

export const seatsToGo = (show: ShowTime) => Math.max(0, show.target_seats - show.seats_pledged);

/** The show time in a shared link if fans can still see it, else the closest to its target. */
export const sharedShowTime = (film: FilmDetail, id: unknown) =>
  film.show_times.find((show) => show.id === id) ?? film.closest_show_time;

/** The preview's words. They count pledges, but never say that the sender pledged. */
export function previewText(t: Translate, film: FilmDetail, show: ShowTime | null) {
  const names = { film: film.title, city: film.city.name };
  if (show?.status === "booked")
    return { title: t("bookedTitle", names), description: t("booked") };
  return {
    title: t("title", names),
    description: show ? t("needed", { seats: seatsToGo(show) }) : t("noShow", names),
  };
}
