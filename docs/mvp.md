# One-month MVP scope

Goal: one UK city soft launch with one distributor and one cinema. A fan can find a film, pledge seats with a saved card, get charged only when the show is booked, and get scanned in at the door.

## In scope (build in this order)

| # | Feature | Screens (design/screens/) | Done when |
|---|---|---|---|
| 1 | Project setup | — | `docker compose up`, web and API both run; CI runs lint + tests |
| 2 | Design system in code | system/ | /dev/components page matches the design system |
| 3 | Discover and film page | Main, Film | Films load from the API; "Demand so far" shown, no forecast score |
| 4 | Sign in with WhatsApp code (email fallback) | SignIn, Verify | One account per verified number; 5 wrong codes locks |
| 5 | Show times and pledge | ShowTimes, Pledge, Confirmed | Max 6 seats; live count vs target; share link |
| 6 | Save card (no charge) | Payment | Stripe SetupIntent; nothing charged |
| 7 | My films | MyFilms | Fan sees pledges and can cancel before booking |
| 8 | Admin films, cities, rights | Admin, AdminFilms | City opens only with rights set |
| 9 | Cinema rules and minimum | CinemaRules, Cinema | Minimum = (run cost + normal slot earnings) ÷ (share per ticket + food profit per guest) |
| 10 | Booking + charge job | Screening, Book | Booked only at target; each pledge charged once; bank-confirmation flow with deadline |
| 11 | Target missed | Missed | Deadline job: nothing charged, cards removed, fans told |
| 12 | Ticket and QR | Ticket | Ticket works offline |
| 13 | Door check-in | CheckIn | Scan once; second scan says "already used" |
| 14 | Refunds and show moved/cancelled | Cancelled, AdminFans, AdminFan | Full refund; reason required; audit log entry |
| 15 | Flagged pledges | AdminFlags | Flagged pledges excluded from totals and invoices |
| 16 | Distributor demand + CSV | Demand | Demand per city; CSV with no fan contact details |
| 17 | Legal pages + cookies | Legal, Cookies | Pages live; consent before analytics |
| 18 | Messages | Alerts, Emails | Booking, charge, ticket and missed-target messages sent |
| 19 | Deploy | — | Staging and production live; go-live checklist done |

Urdu (FilmUrdu, PledgeUrdu, TicketUrdu, MyFilmsUrdu) only if time allows after item 18.

## Out of scope (phase 2)
Creator links, codes and screenings · ticket transfers · referrals · Hindi and Punjabi · forecast and Demand Index · trailer tests · prediction game · group plans · team roles beyond one owner per organisation · distributor billing automation (invoice manually) · Day One Agent.

## Weekly plan
- Week 1: items 1–5 (with mock data where the API isn't ready)
- Week 2: items 6–9 and the API behind 3–5
- Week 3: items 10–15
- Week 4: items 16–19, testing, UAT with 20 fans, deploy
