import { readFile } from "node:fs/promises";
import { join } from "node:path";

import { ImageResponse } from "next/og";
import type { NextRequest } from "next/server";
import { getTranslations } from "next-intl/server";

import { getFilm } from "@/lib/api";
import { formatShowTime } from "@/lib/format";
import { previewText, sharedShowTime } from "@/lib/share";

const APP = join(process.cwd(), "src/app");
const font = readFile(join(APP, "films/[slug]/share-image/SpaceGrotesk-Bold.ttf"));
// The image can't use CSS variables, so their values are read from the same file.
const css = readFile(join(APP, "tokens.css"), "utf8");

/** The 1200 × 630 picture WhatsApp shows for a shared film link. */
export async function GET(
  request: NextRequest,
  { params }: RouteContext<"/films/[slug]/share-image">,
) {
  const { slug } = await params;
  const search = request.nextUrl.searchParams;
  const film = await getFilm(slug, search.get("city") ?? undefined);
  if (!film) return new Response(null, { status: 404 });

  const show = sharedShowTime(film, search.get("show"));
  const t = await getTranslations("Share");
  const tokens = await css;
  const color = (name: string) => tokens.match(new RegExp(`--${name}: (#\\w+);`))?.[1];
  const percent = show && Math.min(100, (show.seats_pledged / show.target_seats) * 100);

  return new ImageResponse(
    <div
      style={{
        width: "100%",
        height: "100%",
        padding: 72,
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
        background: color("night"),
        color: color("text"),
        fontFamily: "Space Grotesk",
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 40 }}>
        <div style={{ display: "flex" }}>
          First<span style={{ color: color("amber") }}>Show</span>
        </div>
        {show && (
          <div style={{ display: "flex", color: color("text-muted") }}>
            {formatShowTime(show.starts_at, film.city.timezone)}
          </div>
        )}
      </div>
      <div style={{ display: "flex", fontSize: 84, lineHeight: 1.1, lineClamp: 3 }}>
        {previewText(t, film, show).title}
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 24, fontSize: 36 }}>
        {show && (
          <div
            style={{ display: "flex", height: 24, borderRadius: 12, background: color("border") }}
          >
            <div
              style={{ width: `${percent}%`, borderRadius: 12, background: color("amber") }}
            />
          </div>
        )}
        <div style={{ display: "flex", justifyContent: "space-between" }}>
          <div style={{ display: "flex" }}>
            {show && t("pledged", { pledged: show.seats_pledged, target: show.target_seats })}
          </div>
          <div style={{ display: "flex", color: color("text-muted") }}>{t("site")}</div>
        </div>
      </div>
    </div>,
    {
      width: 1200,
      height: 630,
      fonts: [{ name: "Space Grotesk", data: await font, weight: 700 }],
      // Short, so the count stays close to the truth.
      headers: { "Cache-Control": "public, max-age=60" },
    },
  );
}
