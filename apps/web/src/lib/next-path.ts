/** Where to go after signing in. Only ever a page on this site. */
export function safeNext(next: unknown, fallback = "/") {
  if (typeof next !== "string" || !next.startsWith("/")) return fallback;
  const base = "http://this.site";
  const url = URL.parse(next, base);
  if (!url || url.origin !== base || url.pathname.startsWith("//")) return fallback;
  return url.pathname + url.search;
}

/** A page of one film in one city, and one show time if given. */
export function filmPath(film: string, city: string, options: { page?: string; show?: string } = {}) {
  const query = new URLSearchParams({ city });
  if (options.show) query.set("show", options.show);
  const page = options.page ? `/${options.page}` : "";
  return `/films/${encodeURIComponent(film)}${page}?${query}`;
}

export const signInPath = (next: string) => `/sign-in?next=${encodeURIComponent(next)}`;
