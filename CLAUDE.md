# FirstShow (firstshow.live)

Fans of Pakistani and Indian films abroad (UK first) pre-save upcoming films and pledge seats for a show time with a saved card. When a show time reaches its target, it is booked with the distributor and a cinema, and only then are the pledgers' cards charged. Distributors pay for verified demand.

## Current goal: one-month MVP
Build ONLY what is in `docs/mvp.md`. Everything else (creator screenings, transfers, referrals, Hindi/Punjabi, forecast, Day One Agent) is phase 2 — do not build it, but do not design code that blocks it.

## Source of truth
- Scope and order of work: `docs/mvp.md`.
- Screens: `design/screens/*.dc.html` (index in `design/SCREENS.md`). Match layout, wording and states. Numbers and names in them are sample data; anything in [BRACKETS] comes from data or settings. These files need a design-tool runtime to render, so read them as code — don't try to open them in a browser.
- Design system: `design/system/` — read `README.md` first, use `tokens.json` for every colour, size, radius and font. Never invent new colours. If a screen and the design system disagree, the design system wins.
- Full requirements: `docs/sdlc/` (exported SDLC package). Use requirement IDs (FR-PLG-01, TC-14 …) in commit messages and tests.

## Stack
- `apps/web`: Next.js (App Router), React, TypeScript, Tailwind with the tokens as CSS variables, next-intl (en now; ur RTL next).
- `services/api`: Python FastAPI, SQLAlchemy + Alembic, PostgreSQL, Redis + Celery for timed jobs. Pydantic schemas; OpenAPI is generated from the code.
- Local: `docker-compose.yml` runs Postgres and Redis.
- Payments: Stripe SetupIntents (save card at pledge), off-session PaymentIntents (charge when booked). Test keys only until go-live.
- Messages: WhatsApp Cloud API one-time codes and templates; email via Resend. Use an email fallback until WhatsApp templates are approved.

## Rules that must never break
- A pledge saves the card; it is charged only if the show time is booked. Missed target: nothing charged, card removed.
- Target = max(cinema minimum, distributor minimum).
- Charging jobs are idempotent: running one twice never charges twice (use idempotency keys).
- Flagged pledges are never counted or billed.
- Fan phone numbers and names are never shown to distributors.
- Never log card data, codes, tokens or secrets. Secrets come from environment variables only; never commit `.env`.
- Every tap target at least 44px; text contrast 4.5:1; switches use role="switch".

## How to work
- One screen or one feature per task, end to end where possible (UI + API + database + tests).
- Before building a screen, read its file in `design/screens/` and match it. Check fan screens at 390px wide, dashboards at 1280px.
- Ask before adding a new dependency or changing the database schema.
- Run the tests before saying a task is done. Keep `README.md` run commands up to date.
