import { render } from "@testing-library/react";
import { NextIntlClientProvider } from "next-intl";
import type { ReactNode } from "react";

import type { City, FilmDetail, ShowTime } from "@/lib/api";

import messages from "../../messages/en.json";

export const birmingham: City = {
  slug: "birmingham",
  name: "Birmingham",
  country_code: "GB",
  timezone: "Europe/London",
};

export const showTime: ShowTime = {
  id: "1",
  starts_at: "2025-03-08T19:30:00Z",
  cinema: "[CINEMA A]",
  status: "open",
  target_seats: 150,
  seats_pledged: 93,
  fan_count: 41,
  ticket_price_minor: 1000,
  booking_fee_minor: 100,
  currency: "GBP",
};

export const film: FilmDetail = {
  slug: "film-one",
  title: "[FILM TITLE ONE]",
  language: "ur",
  genres: ["Drama"],
  release_date: "2025-03-07",
  poster_url: null,
  pledges_open_at: null,
  is_booked: false,
  closest_show_time: showTime,
  runtime_minutes: 134,
  director: null,
  cast_names: [],
  trailer_url: "https://www.youtube.com/watch?v=aqz-KE-bpKQ",
  city: birmingham,
  pledge_deadline_at: null,
  demand: { verified_fans: 1284, cities: 9 },
  show_times: [showTime],
};

export function renderScreen(ui: ReactNode) {
  return render(
    <NextIntlClientProvider locale="en" messages={messages}>
      {ui}
    </NextIntlClientProvider>,
  );
}
