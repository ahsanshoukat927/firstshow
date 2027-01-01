/** Types and calls for the public films API (services/api/app/films.py). */

export type Language = "ur" | "hi" | "pa";
export const LANGUAGES: Language[] = ["ur", "hi", "pa"];

export type City = { slug: string; name: string; country_code: string; timezone: string };

export type ShowTime = {
  id: string;
  starts_at: string;
  cinema: string;
  /** Missed and cancelled ones appear only on a fan's own pledge. */
  status: "open" | "booked" | "missed" | "cancelled";
  target_seats: number;
  seats_pledged: number;
  fan_count: number;
  /** Per seat, in pence and including VAT. */
  ticket_price_minor: number;
  booking_fee_minor: number;
  currency: string;
};

/** All we ever know of a card. `brand` is Stripe's name for it, such as visa. */
export type SavedCard = { id: string; brand: string; last4: string };

/** A fan's own pledge. It counts only when active: its card is saved. */
export type Pledge = {
  id: string;
  status: "pending_card" | "active" | "cancelled" | "expired";
  seats: number;
  card_due_at: string | null;
  created_at: string;
  film_slug: string;
  film_title: string;
  release_date: string | null;
  city: City;
  pledge_deadline_at: string | null;
  show_time: ShowTime;
  card: SavedCard | null;
  /** While waiting for a card: one from another live pledge that can be used again. */
  reusable_card: SavedCard | null;
};

export type FilmSummary = {
  slug: string;
  title: string;
  language: Language;
  genres: string[];
  release_date: string | null;
  poster_url: string | null;
  pledges_open_at: string | null;
  is_booked: boolean;
  closest_show_time: ShowTime | null;
};

export type FilmDetail = FilmSummary & {
  runtime_minutes: number | null;
  director: string | null;
  cast_names: string[];
  trailer_url: string | null;
  city: City;
  pledge_deadline_at: string | null;
  demand: { verified_fans: number; cities: number };
  show_times: ShowTime[];
};

export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

/** Returns null for 404. Any other failure throws, which shows the error screen. */
async function get<T>(path: string, params: Record<string, string | undefined> = {}) {
  const url = new URL(`/v1${path}`, API_URL);
  for (const [name, value] of Object.entries(params)) {
    if (value) url.searchParams.set(name, value);
  }
  // Pledge counts are live, so never cached.
  const response = await fetch(url, { cache: "no-store", signal: AbortSignal.timeout(8000) });
  if (response.status === 404) return null;
  if (!response.ok) throw new Error(`GET /v1${path} returned ${response.status}`);
  return (await response.json()) as T;
}

export const getCities = async () => (await get<City[]>("/cities")) ?? [];

export const getFilms = async (city: string, lang?: Language) =>
  (await get<FilmSummary[]>("/films", { city, lang })) ?? [];

export const getFilm = (slug: string, city?: string) =>
  get<FilmDetail>(`/films/${encodeURIComponent(slug)}`, { city });
