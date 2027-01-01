// British English until Urdu is added.
const LOCALE = "en-GB";

function parts(date: Date, options: Intl.DateTimeFormatOptions) {
  const found = new Intl.DateTimeFormat(LOCALE, options).formatToParts(date);
  return (type: Intl.DateTimeFormatPartTypes) => found.find((p) => p.type === type)?.value ?? "";
}

/** "Sat 8 Mar, 7:30 pm", in the city's own time. */
export function formatShowTime(iso: string, timeZone: string) {
  const get = parts(new Date(iso), {
    timeZone,
    weekday: "short",
    day: "numeric",
    month: "short",
    hour: "numeric",
    minute: "2-digit",
    hour12: true,
  });
  const time = `${get("hour")}:${get("minute")} ${get("dayPeriod").toLowerCase()}`;
  return `${get("weekday")} ${get("day")} ${get("month")}, ${time}`;
}

/** "18 Dec". A plain date such as "2026-12-18" has no time zone, so it is read as UTC. */
export function formatDay(iso: string, timeZone = "UTC") {
  const get = parts(new Date(iso), { timeZone, day: "numeric", month: "short" });
  return `${get("day")} ${get("month")}`;
}

/** Whole days until a deadline, counting a part day as one. */
export function daysUntil(iso: string, now = new Date()) {
  return Math.max(0, Math.ceil((Date.parse(iso) - now.getTime()) / 86_400_000));
}

/** The video id in a YouTube link, or null if it isn't one. */
export function youTubeId(link: string | null) {
  if (!link || !URL.canParse(link)) return null;
  const url = new URL(link);
  const host = url.hostname.replace(/^(www|m)\./, "");
  const id =
    host === "youtu.be"
      ? url.pathname.slice(1)
      : host === "youtube.com"
        ? (url.searchParams.get("v") ?? url.pathname.match(/^\/embed\/([^/]+)/)?.[1])
        : null;
  return id && /^[\w-]{11}$/.test(id) ? id : null;
}

/** "£10.00", from whole pence. */
export function formatMoney(minor: number, currency: string) {
  const format = new Intl.NumberFormat(LOCALE, { style: "currency", currency });
  return format.format(minor / 10 ** (format.resolvedOptions().maximumFractionDigits ?? 2));
}

/** Whole minutes until a time, counting a part minute as one. */
export function minutesUntil(iso: string, now = new Date()) {
  return Math.max(0, Math.ceil((Date.parse(iso) - now.getTime()) / 60_000));
}
