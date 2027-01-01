# FirstShow

Pre-release movie demand platform: fans pledge seats, and screenings are booked when targets are met.

- `apps/web`: Next.js web app
- `services/api`: FastAPI API, database migrations and Celery worker
- `docker-compose.yml`: Postgres and Redis for local development
- `docs/mvp.md`: what we are building, in order

## Set up on Windows (once)

Run everything in PowerShell.

1. Install the tools, then open a new terminal:

   ```powershell
   winget install OpenJS.NodeJS.LTS
   winget install pnpm.pnpm
   winget install astral-sh.uv
   winget install Docker.DockerDesktop
   ```

   You need Node 26. uv downloads the right Python by itself. Start Docker Desktop and wait until it says the engine is running. If it says virtualization is not detected, turn on Intel VT-x or AMD-V (SVM) in the BIOS, run `wsl --install --no-distribution` in an administrator PowerShell, and restart.

2. Create your `.env` from the repo root:

   ```powershell
   Copy-Item .env.example .env
   ```

   Keep `APP_ENV=local` and `CODE_DELIVERY=console`, and fill in the values below. Choose any local password made of letters and numbers, and use it in both places:

   | Variable | Value |
   | --- | --- |
   | `POSTGRES_PASSWORD` | `<password>` |
   | `DATABASE_URL` | `postgresql+psycopg://firstshow:<password>@127.0.0.1:5433/firstshow` |
   | `REDIS_URL` | `redis://127.0.0.1:6379/0` |
   | `AUTH_SECRET` | A random value. Make one with `uv run --no-project python -c "import secrets; print(secrets.token_urlsafe(48))"` |

   Leave the rest empty until the feature that needs them is built. Postgres uses port 5433 so it doesn't clash with one already installed on Windows. The password is set when the database is first created; changing it later means running `docker compose down -v`, which deletes the local data.

3. Install packages:

   ```powershell
   pnpm --dir apps/web install
   uv sync --directory services/api
   ```

## Run

Start Postgres and Redis, then apply database migrations:

```powershell
docker compose up -d --wait
uv run --directory services/api alembic upgrade head
```

Load fake films, fans and pledges to look at. Run it again at any time to reset them. It refuses to run unless `APP_ENV=local` and the database is on your computer:

```powershell
uv run --directory services/api python -m app.sample_data
```

Then use one terminal for each:

```powershell
# Web: http://localhost:3000 (UI components: /dev/components)
pnpm --dir apps/web dev

# API: http://localhost:8000/docs
uv run --directory services/api uvicorn app.main:app --reload

# Celery worker (only needed for timed jobs). Windows needs --pool=solo.
uv run --directory services/api celery -A app.worker:celery_app worker --pool=solo --loglevel=info

# Celery beat: starts the timed jobs. Run exactly one.
uv run --directory services/api celery -A app.worker:celery_app beat --loglevel=info

# Stripe's messages about saved cards. Pledges only count while this runs.
stripe listen --events setup_intent.succeeded --forward-to http://127.0.0.1:8000/v1/webhooks/payments
```

<http://localhost:8000/health/ready> shows whether the API can reach Postgres and Redis.

To sign in, use any number from Ofcom's test range, such as `07700 900123`. The code appears in the API's terminal; nothing is sent. Use Chrome, Edge or Firefox: Safari does not keep secure cookies on `http://localhost`.

The web app expects the API at `http://127.0.0.1:8000`. To use another address, set `NEXT_PUBLIC_API_URL` in `apps/web/.env.local`.

### Saving cards

Cards are saved with Stripe, and nothing is charged. To try it, install the [Stripe CLI](https://docs.stripe.com/stripe-cli), run `stripe login`, and set:

| Variable | File | Value |
| --- | --- | --- |
| `PAYMENT_SECRET_KEY` | `.env` | Your test secret key, `sk_test_...` |
| `PAYMENT_WEBHOOK_SECRET` | `.env` | The `whsec_...` value that `stripe listen --print-secret` prints |
| `NEXT_PUBLIC_PAYMENT_KEY` | `apps/web/.env.local` | Your test publishable key, `pk_test_...` |

Use any future expiry date and any security code with these test cards:

| Card | What happens |
| --- | --- |
| `4242 4242 4242 4242` | Saved |
| `4000 0025 0000 3155` | The bank asks for 3D Secure first |
| `4000 0000 0000 0002` | Declined |

Every five minutes, a timed job removes saved cards that no live pledge needs. It needs both the worker and beat.

### Settings outside your computer

`CODE_DELIVERY` in the API's environment chooses how sign-in codes are sent. The API refuses to start if a value it needs is missing.

| Value | Sends by | Needs |
| --- | --- | --- |
| `console` | The API's terminal. Local only | Nothing |
| `whatsapp` | WhatsApp Cloud API. Email also works if its values are set | `WHATSAPP_TOKEN`, `WHATSAPP_PHONE_ID` and an approved authentication template |
| `email` | Resend. Fans sign in with an email address | `EMAIL_API_KEY`, `EMAIL_FROM` |

Outside your computer, also set `SITE_URL` in the web app (the site's own address, used in shared links), `BOOKING_FEE_MINOR` in the API (pence per seat, including VAT; needed before a show time can open), `AUTH_SECRET`, and the same random `WEB_API_KEY` in the API and the web app. The web app uses it to pass on each visitor's IP address, which limits how many codes one address can ask for.

For payments, set `PAYMENT_SECRET_KEY` and `PAYMENT_WEBHOOK_SECRET` in the API and `NEXT_PUBLIC_PAYMENT_KEY` in the web app before it is built. In Stripe, add a webhook for `setup_intent.succeeded` that points to the API's `/v1/webhooks/payments`; its signing secret is `PAYMENT_WEBHOOK_SECRET`. Live keys are refused unless `APP_ENV=production`. Run the worker and exactly one beat.

Stop Postgres and Redis with `docker compose down`. Data is kept.

## Lint and test

GitHub Actions runs these on every pull request and every push to `main`. The API tests need Postgres and Redis running.

```powershell
pnpm --dir apps/web lint
pnpm --dir apps/web typecheck
pnpm --dir apps/web test
pnpm --dir apps/web build

uv run --directory services/api ruff check .
uv run --directory services/api ruff format --check .
uv run --directory services/api pytest
```

## New database migration

```powershell
uv run --directory services/api alembic revision --autogenerate -m "add films"
```
