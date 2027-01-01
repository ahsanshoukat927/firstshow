/** Where to go after signing in. Only ever a page on this site. */
export function safeNext(next: unknown, fallback = "/") {
  if (typeof next !== "string" || !next.startsWith("/")) return fallback;
  const base = "http://this.site";
  const url = URL.parse(next, base);
  if (!url || url.origin !== base || url.pathname.startsWith("//")) return fallback;
  return url.pathname + url.search;
}

export const signInPath = (next: string) => `/sign-in?next=${encodeURIComponent(next)}`;
