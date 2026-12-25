# FirstShow SDLC documentation package

23 Dec 2026 · @Ahsan

FirstShow is a pre-release demand platform: fans of Pakistani and Indian films living abroad pledge seats for a show time in their city, and the screening is booked only when enough fans have pledged. This tab records what is confirmed, what is missing and what needs a decision; the other tabs hold the full documentation.

## A. Project understanding summary

| Item | Understanding |
| --- | --- |
| Product | FirstShow (firstshow.live), mobile-first website, no native app at launch |
| Problem | Diaspora fans often can’t see these films in their city; distributors choose release cities by guesswork and social-media likes; cinemas risk empty screens on niche films |
| Solution | Verified fans pre-save films and pledge seats per show time with a saved card. A show time is booked when its target is met; cards are charged only then. Distributors pay for this verified demand |
| Launch market | UK diaspora first (Birmingham, Leicester, Bradford, Manchester, Glasgow in the designs); later UAE, Canada, USA, Australia |
| Users | Fans, distributors, cinemas, creators (influencers) and FirstShow admins |
| Revenue | Fee per phone-verified fan (once per film) and a fee per fan-screening ticket; booking fee on fan tickets; fees on creator screenings; later demand-data subscriptions |
| Differentiators | Saved-card pledges per show time, a public time-stamped forecast record including misses, cinemas protected by a minimum, WhatsApp alerts in Urdu, Hindi and Punjabi |
| AI | Staged: measured demand at launch; a pledges-to-tickets rate after 20 finished films; an XGBoost or CatBoost forecast after 50–100 films; Day One Agent (auto-pledging) in v2 |
| Design status | 80 clickable screens on the FirstShow screens design canvas, plus a FirstShow design system (tokens, components, logos) |
| Planned schedule | 12 weeks from 1 Dec 2026 to go-live on 23 Feb 2027, ahead of Eid al-Fitr releases (expected around 9–10 Mar 2027), then 2 weeks of hypercare. Progress since 1 Dec is not recorded in this conversation |
| Your role | Project Manager and Team Lead; team size and members TBD |

## B. Confirmed requirements

These were decided in our conversation and are treated as fixed unless you reopen them.

| ID | Confirmed decision |
| --- | --- |
| CR-01 | Website first (mobile-first), not a native app |
| CR-02 | UK diaspora is the launch market |
| CR-03 | Fans verify a WhatsApp number with a 4-digit code before pre-saving or pledging |
| CR-04 | Pledges are per show time; target = the higher of the cinema minimum and the distributor minimum |
| CR-05 | Cinema minimum = (cost to run the show + what the slot normally earns) ÷ (cinema share per ticket + food and drink profit per guest) |
| CR-06 | The card is saved at pledge and charged only when the screening is booked; card holds are not used |
| CR-07 | Missed target: nothing charged, saved card removed, nearest booked city or streaming alert offered |
| CR-08 | If the bank asks to confirm a charge, the fan gets a deadline; otherwise the seat goes to the next fan |
| CR-09 | A city opens only after the distributor confirms it holds rights there |
| CR-10 | Flagged pledges are left out of totals and never billed |
| CR-11 | QR check-in at the door; tickets work offline |
| CR-12 | Moved or cancelled show: the fan chooses a new time or a full refund |
| CR-13 | Forecasts are ranges and chances only, never “hit” or “flop”; low scores are private to the distributor before release |
| CR-14 | Every forecast is time-stamped before release and published with the real result afterwards, misses included |
| CR-15 | Forecast inputs use only data that existed on the forecast date; a new model goes live only if it beats the old one on unseen films |
| CR-16 | Forecast inputs: pledges, pledge speed, creator campaigns, release clashes, cast and director FirstShow track record; trailer views and search interest only after a terms-of-use check |
| CR-17 | Not doing: script analysis, trailer video analysis, graph neural networks, actor-swap simulator; no blockchain or NFTs at launch |
| CR-18 | Ticket transfer: free or exactly the price paid, once per ticket, until 2 hours before the show; QR pauses until accepted; returns after 24 hours if not accepted |
| CR-19 | Referrals: friend gets a booking-fee discount; referrer gets booking credit (never cash) when the friend’s screening is charged; fraud checks and a review queue |
| CR-20 | Creator codes: creator chooses none, half or all of their per-ticket earnings as a fan discount; posts must be labelled “Ad” |
| CR-21 | Creator screenings: creator hires a screen or half a screen at a cinema-set minimum price, pays a deposit, sets early bird, standard and last-week prices within an admin price cap, and can hand back unsold seats until 48 hours before |
| CR-22 | Business accounts have team roles: distributor Owner, Approver, Viewer; cinema Owner, Manager, Door staff; two-step sign-in |
| CR-23 | Languages: English, Urdu (right to left), Hindi, Punjabi in Shahmukhi and Gurmukhi |
| CR-24 | WhatsApp messages FirstShow sends first use approved templates |
| CR-25 | Day One Agent pledges for fans inside per-seat and monthly limits, with a 24-hour undo; planned for v2, after launch |
| CR-26 | Planned stack: Next.js, React, TypeScript, Tailwind; Python FastAPI; PostgreSQL; Redis and Celery; Stripe-style saved-card payments with payouts; WhatsApp Business Platform; Vercel and Google Cloud Run |

## C. Missing information

Each item is marked **TBD – Requires Stakeholder Confirmation** wherever it appears in the other tabs.

| ID | Missing item | Needed by | Blocks |
| --- | --- | --- | --- |
| MI-01 | Results of the one-week pledge test (planned 1–7 Dec) | Go or no-go | Whole plan |
| MI-02 | Booking fee, price per verified fan, FirstShow ticket fee, default revenue split, creator per-ticket earnings | Sprint 2 | Payments, billing, payouts |
| MI-03 | Referral amounts: friend discount, fan credit, creator bonuses | Sprint 3 | Referrals |
| MI-04 | Creator screening deposit %, final payment days, price cap %, hand-back cutoff (designs use 30%, 7 days, 50%, 48 hours as examples) | Sprint 3 | Creator screenings |
| MI-05 | Legal entity (UK company), registered address, VAT status | Before payments go live | Payments, invoices |
| MI-06 | Payment provider and its availability for that entity | Sprint 2 | Payments |
| MI-07 | First film, distributor, cinemas and creators | Requirements sign-off | UAT, launch |
| MI-08 | Team members, roles and hours; budget | Project start | Resource plan, estimates |
| MI-09 | Legal texts: pledge terms, refunds and transfers, referral terms, creator screening terms, privacy notice, cookie notice | Before UAT | Legal, launch |
| MI-10 | Native-speaker reviewers for Urdu, Hindi, Shahmukhi and Gurmukhi | Before launch | Translations, WhatsApp templates |
| MI-11 | Payout timing, refund timing promises, support reply times | Sprint 2 | Payouts, Help content |
| MI-12 | Data retention periods and hosting region (UK or EU) | Design sign-off | Database, privacy |
| MI-13 | Supported browsers and accessibility target (WCAG 2.2 AA recommended) | Design sign-off | QA |
| MI-14 | Support email address and the business WhatsApp number | Sprint 1 | Messages |
| MI-15 | Terms check for YouTube Data API and Google Trends | Before the forecast stage | Forecast inputs |

## D. Conflicting requirements

| ID | Conflict | Why it matters | Proposed resolution (needs your yes) |
| --- | --- | --- | --- |
| CF-01 | You said “I want to launch with all” features, but the 12-week plan builds the core first and puts the forecast model and Day One Agent after launch | 80 screens and 3 business sides do not fit 12 weeks with a small team | Launch = all screens except the trained forecast (shows “Demand so far”), trailer tests and Day One Agent; those follow in v1.1 and v2 |
| CF-02 | The Hit Score is shown publicly on the film page, but low scores must stay private before release | A public score of 30 would hurt a film and the distributor relationship | Show the public Hit Score only at or above a threshold (TBD, e.g. 60); below it, fans see “Demand so far” |
| CF-03 | Pledges are free in the one-week test, but the product promise is saved-card pledges | Free pledges overstate demand | Keep the test free, but report its pledge-to-ticket assumption separately; saved cards from Sprint 2 |
| CF-04 | Creator screening prices are capped against “the cinema’s normal ticket price”, which is not defined anywhere | The cap cannot be enforced without a base price | Each cinema enters a normal adult price per slot in Private hire |
| CF-05 | Creator earnings are paid from FirstShow’s fee (Prices and fees screen), and creators can also give that money away as fan discounts | If FirstShow’s fee is low, creator earnings could exceed it | Cap creator earnings per ticket at the FirstShow fee; the Prices screen already limits it |
| CF-06 | Full Urdu screens exist only for 4 fan screens; Hindi and Punjabi only for the landing page; WhatsApp is promised in all four languages | Translation scope at launch is unclear | Launch: landing pages in 4 languages, fan core flow in English and Urdu, WhatsApp templates in all 4 |
| CF-07 | The schedule starts 1 Dec 2026, but there is no record that Planning or the pledge test happened | Dates after Requirements may already be late | Re-baseline the plan at the next status meeting with real progress |
| CF-08 | Stripe was proposed, but Stripe may not serve a Pakistan-registered business | Payments cannot launch | Register a UK company, or choose another provider that supports saving cards and charging later (MI-05, MI-06) |

## E. Critical questions for stakeholder confirmation

Answer these first; the rest of the package assumes the proposed answer until you do.

- [ ] **Q1. Pledge test:** did the one-week test run, and what were the visit-to-pledge rate and distributor feedback? (MI-01)
- [ ] **Q2. Launch scope:** do you accept CF-01 (forecast model, trailer tests and Day One Agent after launch)?
- [ ] **Q3. Entity and payments:** will you register a UK company, and which payment provider will you use? (CF-08)
- [ ] **Q4. Prices:** what are the booking fee, price per verified fan, FirstShow ticket fee and default split? (MI-02)
- [ ] **Q5. First partners:** which film, distributor and cinemas will be used for UAT and launch? (MI-07)
- [ ] **Q6. Team:** who is on the team, in which roles and for how many hours a week? (MI-08)
- [ ] **Q7. Hit Score threshold:** below what score is the public Hit Score hidden? (CF-02)
- [ ] **Q8. Languages at launch:** do you accept CF-06?
- [ ] **Q9. Data:** UK or EU hosting, and how long are pledges, payments and messages kept? (MI-12)
- [ ] **Q10. Go-live date:** keep 23 Feb 2027 after re-baselining, or move it? (CF-07)

## How this package is organised

One tab per document; this tab holds the summary and open questions.

1. 1\. Overview and BRD — objectives, stakeholders, business requirements
2. 2\. SRS — roles, 61 functional and 10 non-functional requirements, journeys
3. 3\. SDD — architecture, tech decisions, jobs, security design
4. 4\. Database, API, integrations — data model, API list, integrations
5. 5\. UI/UX and modules — sitemap, 80-page inventory, UI rules, 16 modules
6. 6\. Project plan and WBS — phases, WBS, RACI, communication, decision log
7. 7\. Scrum and roadmap — Scrum setup, sample sprints, 10-phase roadmap with estimates
8. 8\. QA and testing — test strategy, 41 test cases, UAT scripts
9. 9\. DevOps and security — environments, CI/CD, secrets, backups, monitoring, security, compliance
10. 10\. Risks and traceability — 16 risks and the traceability matrix
11. 11\. Release and handover — release, go-live, incidents, SLAs, KPIs, status report, handover

# 1. Project Overview and Business Requirements (BRD)

FirstShow exists to turn diaspora fans’ wish to see a film into verified, paid-for demand that distributors and cinemas can act on before release.

## 1.1 Project overview

| Item | Detail |
| --- | --- |
| Project name | FirstShow (domain firstshow.live); loyalty programme: Day One Family |
| Background | The idea began as movies.live, a behind-the-scenes content platform. It was dropped because studios publish that content on Instagram and YouTube and would not supply exclusives. It became a demand platform |
| Business problem | Diaspora fans miss Pakistani and Indian films that never reach their city; distributors pick cities by guesswork and likes, which are not tied to a person, city or purchase; cinemas risk empty screens on niche films |
| Proposed solution | Fans pre-save and pledge per show time with a saved card; a show is booked when its target is met; distributors buy the verified demand; creators bring fans or hire screens |
| Vision | The place where South Asian cinema meets its audience abroad, and the most trusted source of pre-release demand data for these markets |
| Target audience | Pakistani and Indian diaspora film fans in the UK first (Urdu, Hindi and Punjabi speakers, often mobile and WhatsApp-first); then UAE, Canada, USA, Australia |
| Launch scope | All fan, distributor, cinema, creator and admin flows in the design canvas, with “Demand so far” instead of a trained forecast (see CF-01) |
| Out of scope | Native iOS and Android apps; hosting behind-the-scenes content; blockchain or NFTs; script and trailer video analysis; actor-swap simulator; markets outside the UK at launch; the trained forecast model, trailer tests and Day One Agent until after launch |

**Objectives and success criteria**

| ID | Objective | Measure | Target |
| --- | --- | --- | --- |
| OBJ-01 | Prove fans pledge | Visit-to-pledge rate in the one-week test | Above 10% |
| OBJ-02 | Prove distributors will pay | Distributors who run a paid campaign after the free pilot | TBD – Requires Stakeholder Confirmation |
| OBJ-03 | Prove pledges turn into tickets | Pledges charged ÷ pledges made for booked shows; check-ins ÷ tickets | TBD |
| OBJ-04 | Launch on time | Go-live date met with no open critical defects | 23 Feb 2027 (planned) |
| OBJ-05 | Build a forecast dataset | Finished films with complete pledge and check-in data | 20 films before the first rate model |

**Stakeholders**

| Stakeholder | Interest | Influence |
| --- | --- | --- |
| Founder and Project Manager (Ahsan) | Delivery, scope, investors | Decides |
| Development team (TBD) | Clear requirements, realistic plan | High |
| Distributors | Verified demand, low cost, rights safety | High: first paying customer |
| Cinemas | No-loss screenings, easy check-in, payouts | High: screenings depend on them |
| Creators | Earnings, simple promotion tools | Medium |
| Fans | Seeing films, fair prices, trust in charges | High in aggregate |
| Investors | Traction, data asset | Medium |
| Regulators (ICO, ASA, payment provider rules) | Privacy, ad labelling, payments | Must comply |

**Assumptions:** a UK company will be the contracting entity; a payment provider that saves cards and charges later is available; Meta approves the WhatsApp templates; at least one distributor and two cinemas take part in UAT.

**Constraints:** a small team; a fixed Eid release window; WhatsApp template rules; payment and bank confirmation rules; UK privacy and cookie law.

## 1.2 Current state and future state

Today a distributor guesses, books cinemas, and hopes fans come. FirstShow reverses the order: fans commit first, then the screening is booked.

```mermaid
flowchart LR
  subgraph Today
    A1[Distributor guesses cities] --> A2[Books cinemas] --> A3[Markets the film] --> A4[Hopes fans come]
  end
  subgraph FirstShow
    B1[Distributor opens rights-cleared cities] --> B2[Fans pre-save and pledge with saved card] --> B3{Target met?}
    B3 -- yes --> B4[Cinema confirms, cards charged, tickets sent]
    B3 -- no --> B5[Nothing charged, card removed]
  end
```

## 1.3 Business requirements

| ID | Business requirement | Priority |
| --- | --- | --- |
| BR-01 | Fans can discover upcoming films for their city and pre-save them | Must Have |
| BR-02 | Fans can pledge seats per show time with a saved card that is charged only if the show is booked | Must Have |
| BR-03 | Distributors can run campaigns only in cities where they hold rights and see verified demand | Must Have |
| BR-04 | Cinemas can set rules so every accepted screening is profitable, and check fans in | Must Have |
| BR-05 | FirstShow can bill distributors per verified fan and take fees from tickets | Must Have |
| BR-06 | Creators can promote campaigns with tracked links and codes and be paid | Should Have |
| BR-07 | Creators can hire screens and sell tickets with their own prices and codes | Should Have |
| BR-08 | Fans can transfer tickets at face value and earn credit by inviting friends | Should Have |
| BR-09 | Admins can manage films, rights, fraud, prices, messages, refunds and data requests | Must Have |
| BR-10 | The product works in English, Urdu, Hindi and Punjabi, with alerts on WhatsApp | Must Have (scope per CF-06) |
| BR-11 | FirstShow publishes demand measures and, later, forecasts with a public accuracy record | Should Have |
| BR-12 | Fans can let an agent pledge for them within limits | Could Have (v2) |

## 1.4 Business rules

| ID | Rule |
| --- | --- |
| BRU-01 | A fan account = one verified WhatsApp number |
| BRU-02 | Show-time target = max(cinema minimum, distributor minimum) |
| BRU-03 | No charge unless the show is booked; no card holds |
| BRU-04 | Flagged pledges are excluded from totals and billing |
| BRU-05 | Pledges are limited to 6 seats per fan per show (from the designs) |
| BRU-06 | Transfers: free or face value, once per ticket, until 2 hours before |
| BRU-07 | Referral credit is booking credit only, never cash; limit of 10 friends a month (from the designs) |
| BRU-08 | Creator screening prices cannot exceed the admin cap over the cinema’s normal price |
| BRU-09 | First campaign for a distributor is free (pilot), if the admin switch is on |
| BRU-10 | Posts that earn creators money must be labelled “Ad” |

## 1.5 Non-functional business needs

Trust (money moves exactly as promised), speed on mobile (fans arrive from WhatsApp links on phones), availability around release windows and opening nights, privacy (UK GDPR), and accessibility (44px tap targets, 4.5:1 text contrast).

**Business priorities:** 1) pledges and saved-card charging, 2) distributor demand and booking, 3) cinema rules and check-in, 4) creator tools, 5) referrals and transfers, 6) forecasting. Business risks are in the Risk Register tab.

# 2. Software Requirements Specification (SRS)

The SRS lists 61 functional requirements (FR) in 16 modules, the non-functional requirements (NFR), the role-permission matrix and the main user journeys. Screen names refer to the FirstShow screens design canvas.

## 2.1 User roles and permissions

| Role | Description | Can | Cannot | Approves |
| --- | --- | --- | --- | --- |
| Fan | Verified diaspora film fan | Browse, pre-save, pledge, pay, transfer, refer, buy creator screening tickets, set alerts, use Day One Agent (v2) | See other fans’ data, exceed seat limits | Their own transfers and agent pledges |
| Distributor Owner | Company admin | Everything for their company incl. billing and team | Open cities without rights | Bookings, campaigns, team changes |
| Distributor Approver | Campaign manager | Create campaigns, approve screenings that charge fans, message fans | Billing details, team | Bookings |
| Distributor Viewer | Analyst | See demand, forecasts, reports | Change anything | None |
| Cinema Owner | Cinema admin | Everything for the cinema incl. bank details and team | See other cinemas | Offers, hire requests |
| Cinema Manager | Programming manager | Offer times, set rules, accept hire, see payouts | Bank details, team | Offers, hire requests |
| Door staff | Front-of-house | Check-in and guest lists only | Payouts, rules | None |
| Creator | Influencer | Tracked links and codes, hire screens, set prices and codes, see sales and payouts | Change cinema rules, exceed the price cap | Their own screenings |
| Admin | FirstShow team | Films and rights, fraud review, fan support actions, prices, referrals, templates, forecast inputs | Act without an audit reason; see full card numbers | Refunds, held rewards, model releases |

**Data visibility:** fans see their own data; distributors see aggregated and pseudonymised demand for their films (no fan phone numbers); cinemas see guest names for their screenings; creators see counts and sales, never fan contact details; admins see masked phone numbers and reveal them only with a logged reason.

## 2.2 Functional requirements

Priority uses MoSCoW: M = Must Have, S = Should Have, C = Could Have, W = Won’t Have at launch.

**AUTH – Sign-in and accounts**

| ID | Requirement | Role | Preconditions | Input → Output | Rules and acceptance criteria | Pri |
| --- | --- | --- | --- | --- | --- | --- |
| FR-AUTH-01 | Verify WhatsApp number | Fan | None | Phone number → 4-digit code via WhatsApp, SMS fallback → session | Code expires (TBD minutes); 5 wrong tries lock for a period; one account per number | M |
| FR-AUTH-02 | Business sign-in | Distributor, cinema, creator, admin | Invited or signed up | Email → magic link + two-step code → session | Two-step required for anyone who can move money; idle sign-out after 12 hours | M |
| FR-AUTH-03 | Team and roles | Distributor, cinema Owner | Owner signed in | Invite email + role → invite valid 7 days | Always at least one Owner; removal signs the person out everywhere | M |
| FR-AUTH-04 | Session expiry | All | Signed in | 30 days or new device → sign in again | Pledges and tickets kept | M |

**FILM – Discovery**

| ID | Requirement | Role | Preconditions | Input → Output | Rules and acceptance criteria | Pri |
| --- | --- | --- | --- | --- | --- | --- |
| FR-FILM-01 | Discover films by city | Fan | City known | City, language filter → film list with pledge progress | Only rights-cleared cities; filters Urdu, Hindi, Punjabi | M |
| FR-FILM-02 | Film page | Fan | Film published | Film id → trailer, details, Hit Score or “Demand so far”, city progress, chance of booking | Public Hit Score only above threshold (CF-02) | M |
| FR-FILM-03 | Pre-save | Fan | Verified | Film, format (cinema, streaming, either) → saved film + alerts | Counts as one verified fan for billing once per film | M |

**PLG – Pledges**

| ID | Requirement | Role | Preconditions | Input → Output | Rules and acceptance criteria | Pri |
| --- | --- | --- | --- | --- | --- | --- |
| FR-PLG-01 | Choose show time | Fan | City open | Show times with own targets and progress | Target = max(cinema min, distributor min) | M |
| FR-PLG-02 | Pledge seats | Fan | Verified | Seats 1–6 → pledge record, price summary | Max 6 per fan per show; codes and credit applied before payment | M |
| FR-PLG-03 | Cancel pledge | Fan | Show not booked | Pledge → cancelled, card removed if unused | Free before booking | M |
| FR-PLG-04 | Target reached | System | Pledges ≥ target, cinema offer accepted, distributor approved | → show booked, charges started | Flagged pledges excluded | M |
| FR-PLG-05 | Target missed | System | Deadline passed | → pledges closed, cards removed, alternatives offered | Nothing charged | M |

**PAY – Payments**

| ID | Requirement | Role | Preconditions | Input → Output | Rules and acceptance criteria | Pri |
| --- | --- | --- | --- | --- | --- | --- |
| FR-PAY-01 | Save card | Fan | Pledge created | Card or phone wallet via provider-hosted fields → saved payment method | FirstShow never stores card numbers | M |
| FR-PAY-02 | Charge on booking | System | Show booked | Saved method → charge for seats + fee − discounts | Off-session charge; receipt on WhatsApp | M |
| FR-PAY-03 | Bank confirmation | Fan | Charge needs confirmation | → message with link and deadline | Seat released to next fan after deadline | M |
| FR-PAY-04 | Refunds | Fan, admin | Show cancelled or admin refund | → full refund to original card | Refund time TBD (typically 5–10 days) | M |
| FR-PAY-05 | Payouts | Cinema, distributor, creator | Show held | → payout after set days | Timing TBD (examples: cinemas 7, creators 14 days) | M |

**BKG – Booking and screenings**

| ID | Requirement | Role | Preconditions | Input → Output | Rules and acceptance criteria | Pri |
| --- | --- | --- | --- | --- | --- | --- |
| FR-BKG-01 | Request screening | Distributor | City demand visible | City, film → request to cinemas | Cinemas see pledged seats | M |
| FR-BKG-02 | Offer times | Cinema | Request received | Times → offer | Times below the cinema minimum are rejected | M |
| FR-BKG-03 | Approve booking | Distributor Approver | Target met, offer exists | → booked screening | Only Approver or Owner | M |
| FR-BKG-04 | Move or cancel show | Distributor, cinema | Show booked | New time or cancel → fans choose new time or full refund | All affected fans messaged | M |

**TKT – Tickets, check-in, transfer**

| ID | Requirement | Role | Preconditions | Input → Output | Rules and acceptance criteria | Pri |
| --- | --- | --- | --- | --- | --- | --- |
| FR-TKT-01 | Ticket with QR | Fan | Charged | → ticket, QR, calendar file | Works offline | M |
| FR-TKT-02 | Door check-in | Door staff | Show day | QR scan or typed code → valid or invalid | Shows name and “transferred from” | M |
| FR-TKT-03 | Transfer ticket | Fan | Ticket, more than 2 h before show | Seats, free or face value, friend’s number → pending transfer | Once per ticket; QR paused; 24 h expiry | S |
| FR-TKT-04 | Accept transfer | Friend | Transfer link | Verify, pay if not free → new ticket | Sender refunded after friend pays | S |

**NOT – Notifications**

| ID | Requirement | Role | Preconditions | Input → Output | Rules and acceptance criteria | Pri |
| --- | --- | --- | --- | --- | --- | --- |
| FR-NOT-01 | WhatsApp alerts | System | Opted in | Event → approved template message in fan’s language | Quiet hours respected; opt-out works | M |
| FR-NOT-02 | Emails | System | Business user | Event → email (offers, invoices, statements) | Per-person email settings | M |
| FR-NOT-03 | Dashboard inbox | Business users | Signed in | Events → inbox with unread count | Links to the item | S |

**DST – Distributor**

| ID | Requirement | Role | Preconditions | Input → Output | Rules and acceptance criteria | Pri |
| --- | --- | --- | --- | --- | --- | --- |
| FR-DST-01 | Create campaign | Distributor | Account | Film, release date, trailer, cast, director, minimum, cities → draft, then live | Cities only with confirmed rights | M |
| FR-DST-02 | Demand view | Distributor | Campaign live | → verified demand by city and show time, CSV export | No fan contact data | M |
| FR-DST-03 | Message fans | Distributor Approver | Campaign live | Template, cities → WhatsApp send | Test send to self first | S |
| FR-DST-04 | Billing | Distributor Owner | Campaign ran | → invoices per verified fan and per ticket | Pilot free; flagged never billed | M |
| FR-DST-05 | Creator rankings | Distributor | Creators exist | → ranking by verified tickets, invite | Ranked by tickets, not followers | S |
| FR-DST-06 | Trailer and poster tests | Distributor | Verified fans | Variants → vote results | After launch | C |

**CIN – Cinema**

| ID | Requirement | Role | Preconditions | Input → Output | Rules and acceptance criteria | Pri |
| --- | --- | --- | --- | --- | --- | --- |
| FR-CIN-01 | Screening rules | Cinema Manager | Account | Costs, share, food profit per slot → minimum per show time | Formula BRU-02 / CR-05 | M |
| FR-CIN-02 | Booked and payouts | Cinema | Shows booked | → list, statements | Download statements | M |
| FR-CIN-03 | Private hire slots | Cinema Manager | Account | Slot, seats, costs, margin, deposit, normal price → open slot with minimum hire price | Creators cannot offer less | S |

**CRE – Creator promotion**

| ID | Requirement | Role | Preconditions | Input → Output | Rules and acceptance criteria | Pri |
| --- | --- | --- | --- | --- | --- | --- |
| FR-CRE-01 | Tracked link and code | Creator | Account | → link, code, attribution of tickets | Own tickets don’t count | S |
| FR-CRE-02 | Fan discount split | Creator | Code exists | None, half, all → code discount | Applies to new pledges only | S |
| FR-CRE-03 | Invite creators | Creator | Account | Invite link → bonus at 50 verified tickets | Amount TBD | C |
| FR-CRE-04 | Creator payouts | Creator | Sales exist | → statements, payouts | Counted after check-in | S |

**CSC – Creator screenings**

| ID | Requirement | Role | Preconditions | Input → Output | Rules and acceptance criteria | Pri |
| --- | --- | --- | --- | --- | --- | --- |
| FR-CSC-01 | Hire a screen | Creator | Distributor approved creator screenings in the city | Slot, whole or half → hire request, deposit | Half = 55% of hire (designs); deposit refunded if declined | S |
| FR-CSC-02 | Price tiers and codes | Creator | Hire accepted | Early bird, standard, last week, codes → sales page | Cap over normal price; codes not on early bird | S |
| FR-CSC-03 | Fan buys creator ticket | Fan | Sales open | Tickets, code → instant ticket | Full refund if cancelled | S |
| FR-CSC-04 | Hand back unsold seats | Creator | Until 48 h before | → seats returned to cinema | No refund for those seats | S |
| FR-CSC-05 | Missed final payment | System | Due date passed | → screening cancelled, fans refunded, deposit kept by cinema | Automatic | S |

**REF – Referrals**

| ID | Requirement | Role | Preconditions | Input → Output | Rules and acceptance criteria | Pri |
| --- | --- | --- | --- | --- | --- | --- |
| FR-REF-01 | Invite friends | Fan | Verified | Link and code → friend discount, referrer credit on charge | Credit not cash, 12 months, 10 friends a month | S |
| FR-REF-02 | Referral fraud review | Admin | Held rewards | Approve or block → reward released or removed | Same card, device, bursts flagged | S |

**ADM – Admin**

| ID | Requirement | Role | Preconditions | Input → Output | Rules and acceptance criteria | Pri |
| --- | --- | --- | --- | --- | --- | --- |
| FR-ADM-01 | Films and rights | Admin | None | Film, countries, rights approval → film live | Rights required per city | M |
| FR-ADM-02 | Flagged pledges | Admin | Flags exist | Review → keep or remove | Removed pledges never billed | M |
| FR-ADM-03 | Fan record and support actions | Admin | Fan exists | Refund, resend, undo transfer, remove pledge → done + audit entry | Reason required | M |
| FR-ADM-04 | Prices and fees | Admin | None | Fees, split, payouts, creator screening limits → saved for new campaigns | Live campaigns keep agreed prices | M |
| FR-ADM-05 | Message templates | Admin | None | Templates per language and channel | WhatsApp templates need Meta approval | M |
| FR-ADM-06 | Data requests | Admin | Request received | Export or delete → completed within deadline | Deadline TBD (UK GDPR one month) | M |

**DAT – Demand data and forecast**

| ID | Requirement | Role | Preconditions | Input → Output | Rules and acceptance criteria | Pri |
| --- | --- | --- | --- | --- | --- | --- |
| FR-DAT-01 | Demand so far | Distributor, fan | Pledges exist | → measured counts | Default until 20 finished films | M |
| FR-DAT-02 | Forecast by city | Distributor | 50–100 finished films | → range, chance, reasons | CR-13 to CR-16 | C |
| FR-DAT-03 | Public forecast record and Demand Index | Public | Forecasts exist | → forecast vs result, monthly index | Misses included | C |
| FR-DAT-04 | Feature snapshots | System | Daily | → inputs stored as of each date | No leakage | S |

**I18N – Languages**

| ID | Requirement | Role | Preconditions | Input → Output | Rules and acceptance criteria | Pri |
| --- | --- | --- | --- | --- | --- | --- |
| FR-I18N-01 | Language choice and right-to-left layout | Fan | None | Language → translated screens, RTL for Urdu and Shahmukhi | Scope per CF-06 | M |

**AGT – Day One Agent (v2)**

| ID | Requirement | Role | Preconditions | Input → Output | Rules and acceptance criteria | Pri |
| --- | --- | --- | --- | --- | --- | --- |
| FR-AGT-01 | Agent rules and limits | Fan | Verified, permission given | Cast, Hit Score, cities, days, seats, limits → active agent | Per-seat and monthly caps | W |
| FR-AGT-02 | Auto-pledge and undo | System, fan | Matching film opens | → pledge, WhatsApp notice, 24 h undo, activity log | Never exceeds caps; bank confirmations stay with the fan | W |

## 2.3 Non-functional requirements

| ID | Category | Requirement |
| --- | --- | --- |
| NFR-01 | Performance | Fan pages load in under 2.5 s (largest contentful paint) on a mid-range phone over 4G (recommended target) |
| NFR-02 | Availability | 99.5% monthly uptime; 99.9% on opening-night windows (recommended, TBD) |
| NFR-03 | Scale | Handle pledge bursts after a WhatsApp campaign: 500 pledges a minute without errors (recommended, TBD) |
| NFR-04 | Security | OWASP Top 10 covered; PCI handled by the payment provider (no card data stored) |
| NFR-05 | Privacy | UK GDPR, PECR cookie consent, ICO registration |
| NFR-06 | Accessibility | WCAG 2.2 AA (recommended); 44px targets; 4.5:1 contrast; screen-reader roles on controls |
| NFR-07 | Localisation | Right-to-left support; Urdu numerals on Urdu screens |
| NFR-08 | Auditability | Every money action and admin action logged with who, when, why |
| NFR-09 | Offline | Tickets and QR available without connection |
| NFR-10 | Browsers | Latest two versions of Chrome, Safari (iOS), Samsung Internet, Edge, Firefox (recommended) |

## 2.4 Main user journeys

Each journey lists entry, actions, system and backend steps, data, messages, and success, failure and alternative paths.

| ID | Journey | Entry | Success | Failure | Alternative |
| --- | --- | --- | --- | --- | --- |
| UJ-01 | Fan pledges | WhatsApp or creator link → Film page | Pledge saved, card saved, confirmation message | Card declined: retry or other card | Wrong code: resend; no show times: pre-save only |
| UJ-02 | Show booked and charged | Target reached | Cards charged, tickets sent | Bank confirm missed: seat released | Show moved: new time or refund |
| UJ-03 | Target missed | Deadline | Cards removed, alternatives offered | n/a | Agent or fan pledges in nearby city |
| UJ-04 | Distributor campaign to booking | Create campaign | Booked screenings | Rights not confirmed: city stays closed | Cinema declines: ask other cinemas |
| UJ-05 | Ticket transfer | Ticket → Transfer | Friend accepts, new QR, refund if paid | Not accepted: returned after 24 h | Sender cancels: QR works again |
| UJ-06 | Creator screening | Creator → Hire a screen | Show sold, creator paid after show | Final payment missed: cancelled, fans refunded | Seats handed back to cinema |

**UJ-01 and UJ-02: pledge, booking and charge**

```mermaid
sequenceDiagram
  actor Fan
  participant Web as FirstShow web
  participant API as API (FastAPI)
  participant DB as PostgreSQL
  participant Pay as Payment provider
  participant WA as WhatsApp API
  Fan->>Web: Open film, choose show time, 2 seats
  Web->>API: POST /pledges
  API->>DB: insert pledge (status pending_card)
  API->>Pay: create setup intent
  Pay-->>Web: hosted card form
  Fan->>Pay: enter card or wallet
  Pay-->>API: webhook setup_succeeded
  API->>DB: pledge status active
  API->>WA: pledge confirmed message
  Note over API,DB: Later, target reached and booking approved
  API->>Pay: off-session charge per pledge
  alt charge succeeds
    Pay-->>API: payment_succeeded
    API->>DB: ticket issued
    API->>WA: ticket link
  else bank asks to confirm
    Pay-->>API: requires_action
    API->>WA: confirm by deadline
  end
```

**UJ-04: distributor campaign to booking**

```mermaid
flowchart TD
  A[Distributor creates campaign] --> B{Rights confirmed for city?}
  B -- no --> B1[City stays closed]
  B -- yes --> C[City opens for pre-saves and pledges]
  C --> D[Distributor requests screenings]
  D --> E[Cinemas offer times at or above their minimum]
  E --> F{Show time target met?}
  F -- no --> G[Deadline: close, nothing charged]
  F -- yes --> H[Approver books screening]
  H --> I[Cards charged, tickets sent, cinema guest list]
  I --> J[Show night check-in]
  J --> K[Payouts and invoices]
```

# 3. Software Design Document (SDD)

FirstShow is a Next.js web app in front of a Python FastAPI service, with PostgreSQL as the system of record, Redis and Celery for timed jobs, and a separate forecast service added after launch. Items marked **Confirmed** were chosen in our conversation; **Recommended** items are proposals for your team to confirm.

## 3.1 System architecture

```mermaid
flowchart LR
  subgraph Clients
    F[Fan mobile web]
    B[Business dashboards: distributor, cinema, creator, admin]
    D[Door check-in on phone]
  end
  CF[Cloudflare DNS, CDN, firewall, bot check]
  subgraph Vercel
    W[Next.js web app]
  end
  subgraph GCP[Google Cloud Run]
    A[FastAPI API]
    Q[Celery workers and scheduler]
    FC[Forecast service - after launch]
  end
  PG[(PostgreSQL + PostGIS)]
  R[(Redis)]
  S3[(Object storage: posters, PDFs)]
  PAY[Payment provider: saved cards, charges, payouts]
  WA[WhatsApp Business Platform]
  EM[Email provider]
  OBS[Sentry, PostHog, uptime monitoring]
  F & B & D --> CF --> W --> A
  A --> PG
  A --> R
  Q --> PG
  Q --> R
  A --> S3
  A <--> PAY
  Q --> WA
  Q --> EM
  FC --> PG
  W -.-> OBS
  A -.-> OBS
```

## 3.2 Technology decisions

| Layer | Choice | Status |
| --- | --- | --- |
| Frontend | Next.js (App Router), React, TypeScript | Confirmed |
| Styling | Tailwind with FirstShow design-system tokens as CSS variables | Confirmed (design system) |
| Languages | next-intl; English, Urdu RTL, Hindi, Punjabi (Shahmukhi RTL, Gurmukhi) | Confirmed |
| Forms and data | React Hook Form + Zod; TanStack Query | Recommended |
| Maps and charts | MapLibre + OpenStreetMap; Recharts | Recommended |
| Backend | Python FastAPI, SQLAlchemy, Alembic, Pydantic | Confirmed |
| Jobs | Celery + Redis (charging, deadlines, payouts, messages, daily snapshots) | Confirmed |
| Database | PostgreSQL (managed), PostGIS for nearest city | Confirmed (PostGIS recommended) |
| Payments | Stripe-style: setup intents to save cards, off-session charges, Connect-style payouts | Recommended; provider TBD (CF-08) |
| Messaging | WhatsApp Business Platform (Cloud API or a provider such as Twilio); email via Resend or SendGrid | Confirmed WhatsApp; email provider recommended |
| Hosting | Vercel (web), Google Cloud Run (API, workers), Cloudflare | Confirmed |
| Monitoring | Sentry, PostHog (consent-aware), uptime monitor | Recommended |
| Forecast | Python, scikit-learn, XGBoost or CatBoost, SHAP, MLflow | Confirmed for after launch |
| Agent (v2) | LLM with tool calling for conversation; rules engine for pledging decisions | Recommended |

## 3.3 Frontend architecture

One Next.js app with route groups: `(fan)` mobile-first public pages, `(distributor)`, `(cinema)`, `(creator)`, `(admin)` dashboards, and localised marketing pages. Server components fetch through a typed API client generated from the FastAPI OpenAPI schema (recommended). Shared components come from the FirstShow design system (`fs-` classes: buttons, chips, inputs, switches, pills, cards, tickets, headers). Tickets are cached on the device so the QR works offline.

## 3.4 Backend architecture

One FastAPI service organised by module (auth, films, campaigns, pledges, payments, bookings, tickets, transfers, creators, creator screenings, referrals, notifications, admin, data). Business rules live in service classes, never in route handlers. Money-moving steps are idempotent (idempotency keys on every charge and refund) and run in Celery jobs with retries. Webhooks from the payment provider and WhatsApp are verified by signature and processed once.

**Timed jobs (Celery beat):** pledge deadlines, booking charges, bank-confirmation deadlines, transfer expiry, creator final-payment due dates, payouts, daily feature snapshots, quiet-hours message queue.

## 3.5 Authentication and authorisation

| Area | Design |
| --- | --- |
| Fans | WhatsApp one-time code (authentication template), SMS fallback; JWT access token (short) + refresh token in an http-only cookie (recommended) |
| Business users | Email magic link + two-step code; required for anyone who can approve charges or see payouts |
| Authorisation | Role-based access per organisation: each request carries user, organisation and role; permissions checked in the service layer against the matrix in SRS 2.1 |
| Admin | Separate admin role; sensitive reveals (full phone number) need a reason and are logged |

## 3.6 Notifications

Events (pledge saved, target reached, charged, bank confirmation needed, show moved, transfer sent, referral credit) are written to an outbox table and sent by workers. WhatsApp uses approved templates per language; free-form replies only inside the 24-hour customer-service window. Email covers business users. The dashboard inbox reads the same events.

## 3.7 Logging, monitoring and security

Structured JSON logs with request ids; Sentry for errors; uptime checks on fan pages, API and webhooks; PostHog funnels only after cookie consent. Security: TLS everywhere, encrypted database and backups, secrets in a secret manager, rate limits on sign-in codes and pledges, Cloudflare Turnstile bot checks on public forms, audit log for money and admin actions. Full detail in the Security part of the DevOps tab.

## 3.8 Scalability

The heaviest load is a burst of pledges after a WhatsApp campaign or a creator post. Live counters are cached in Redis and written to PostgreSQL asynchronously; Cloud Run scales the API horizontally; charges on booking are batched through the job queue with rate limits matching the payment provider’s.

# 4. Database, API and Integrations

No database fields or endpoints were fixed in our conversation, so everything in this tab is a **Recommendation** built from the confirmed rules; the team confirms it at Design sign-off.

## 4.1 Entity relationship diagram (proposed)

```mermaid
erDiagram
  USERS ||--o| FAN_PROFILES : has
  USERS ||--o{ MEMBERSHIPS : belongs
  ORGANIZATIONS ||--o{ MEMBERSHIPS : has
  ORGANIZATIONS ||--o{ CAMPAIGNS : runs
  FILMS ||--o{ CAMPAIGNS : promoted_by
  FILMS ||--o{ FILM_RIGHTS : licensed_in
  CAMPAIGNS ||--o{ CAMPAIGN_CITIES : opens
  CINEMAS ||--o{ SCREENS : has
  CINEMAS ||--o{ SCREENING_RULES : sets
  CAMPAIGN_CITIES ||--o{ SHOW_TIMES : offers
  SCREENS ||--o{ SHOW_TIMES : hosts
  SHOW_TIMES ||--o{ PLEDGES : receives
  FAN_PROFILES ||--o{ PLEDGES : makes
  PLEDGES ||--o| PAYMENTS : charged_by
  PLEDGES ||--o{ TICKETS : becomes
  TICKETS ||--o{ TRANSFERS : moved_by
  TICKETS ||--o{ CHECKINS : scanned
  FAN_PROFILES ||--o{ PRESAVES : saves
  CREATORS ||--o{ PROMO_CODES : owns
  CREATORS ||--o{ HIRE_BOOKINGS : hires
  SHOW_TIMES ||--o| HIRE_BOOKINGS : hired_as
  HIRE_BOOKINGS ||--o{ PRICE_TIERS : sells
  FAN_PROFILES ||--o{ REFERRALS : invites
  ORGANIZATIONS ||--o{ INVOICES : billed
  ORGANIZATIONS ||--o{ PAYOUTS : paid
  USERS ||--o{ AUDIT_LOG : acts
  FILMS ||--o{ FORECASTS : predicted
  FILMS ||--o{ FEATURE_SNAPSHOTS : measured
```

## 4.2 Tables (proposed)

Every table has `id` (UUID, primary key), `created_at`, `updated_at`; money is stored as integer minor units plus `currency`.

| Table | Purpose | Key fields (proposed) | Keys, indexes, constraints |
| --- | --- | --- | --- |
| users | Anyone who signs in | phone\_e164, email, role\_type, language, verified\_at, two\_step\_enabled | Unique phone\_e164; unique email |
| fan\_profiles | Fan settings | user\_id, home\_city, alert\_prefs (json), quiet\_hours, day\_one\_level | FK users |
| organizations | Distributor, cinema or creator account | type, name, address, vat\_number, payout\_account\_ref | Index type |
| memberships | People in an organization | user\_id, organization\_id, role (owner, approver, viewer, manager, door\_staff) | Unique (user, organization) |
| films | Catalogue | title, language, genres, release\_date, cast (json), director, trailer\_url, status | Index release\_date |
| film\_rights | Where a film may be shown | film\_id, organization\_id, country, city, confirmed\_at | Unique (film, city) |
| campaigns | A distributor’s campaign | film\_id, organization\_id, distributor\_minimum, status, is\_pilot | FK films, organizations |
| campaign\_cities | Cities open for pledges | campaign\_id, city, opens\_at, deadline\_at | Requires film\_rights row |
| cinemas, screens | Venues | cinemas: name, address, geo point; screens: cinema\_id, name, seats | PostGIS index on geo |
| screening\_rules | Cinema minimum per slot type | cinema\_id, day\_of\_week, start\_time, run\_cost, normal\_earnings, share\_pct, food\_profit\_per\_guest, normal\_price | Minimum computed, not stored |
| show\_times | A bookable slot | campaign\_city\_id, screen\_id, starts\_at, target\_seats, status (open, booked, missed, cancelled) | Index (status, starts\_at) |
| presaves | Fan saved a film | fan\_id, film\_id, format | Unique (fan, film) |
| pledges | Seats pledged | fan\_id, show\_time\_id, seats (1–6), status, source (direct, creator, agent), promo\_code\_id, credit\_used, flagged | Check seats 1–6; index (show\_time, status) |
| payment\_methods | Saved card reference | fan\_id, provider\_ref, brand, last4 | Never card numbers |
| payments | Charges and refunds | pledge\_id or order\_id, amount, fee, discount, status, provider\_ref, idempotency\_key | Unique idempotency\_key |
| tickets | Entry rights | pledge\_id or order\_id, holder\_fan\_id, seat\_count, qr\_secret, status (valid, paused, used, void) | Unique qr\_secret |
| transfers | Ticket moves | ticket\_id, from\_fan, to\_phone, mode (free, face\_value), status, expires\_at | One transfer per ticket |
| checkins | Door scans | ticket\_id, scanned\_by, scanned\_at | Index ticket\_id |
| creators | Creator details | organization\_id, handle, discount\_split | Unique handle |
| promo\_codes | Codes | creator\_id, code, discount, max\_uses, uses, expires\_at, scope | Unique code |
| hire\_slots, hire\_bookings | Private hire | slot: show\_time\_id, min\_hire, deposit\_pct; booking: creator\_id, size (whole, half), deposit\_paid, final\_due\_at, status | FK show\_times |
| price\_tiers | Creator screening tiers | hire\_booking\_id, name, price, seats, ends\_at, order | Price ≤ cap (checked in service) |
| creator\_orders | Instant ticket purchases | fan\_id, hire\_booking\_id, tier\_id, quantity, payment\_id |  |
| referrals | Invites | referrer\_fan\_id, referred\_user\_id, code, status (joined, waiting, rewarded, held, blocked) | Index status |
| credits | Booking credit ledger | fan\_id, amount, reason, expires\_at | Ledger, never edited |
| invoices, payouts | Billing and payouts | organization\_id, period, lines (json), amount, status |  |
| messages | Outbox and log | user\_id, channel, template, language, status, sent\_at | Index status |
| agent\_rules, agent\_actions (v2) | Day One Agent | rules (json), caps, active; actions: type, pledge\_id, reason, undo\_until |  |
| feature\_snapshots, forecasts | Data | snapshot\_date, film\_id, city, inputs (json); forecast: range, probability, reasons, published\_at, actual | Forecast rows never edited |
| audit\_log | Who did what | actor\_id, action, target, reason, before, after | Append-only |

**Data retention:** TBD – Requires Stakeholder Confirmation (MI-12). Recommended: payment and invoice records 6 years (UK tax), messages 12 months, removed card references deleted at once, audit log 6 years.

## 4.3 API inventory (proposed, REST, JSON, `/v1`)

All endpoints need a signed-in user unless marked Public. Status of every row: requires technical confirmation.

| API ID | Method and path | Purpose | Access | Tables |
| --- | --- | --- | --- | --- |
| API-01 | POST /auth/otp | Send WhatsApp code | Public, rate-limited | users |
| API-02 | POST /auth/otp/verify | Verify code, start session | Public | users, fan\_profiles |
| API-03 | POST /auth/magic-link | Business sign-in link | Public | users |
| API-04 | GET /films?city=&lang= | Discover films | Public | films, campaign\_cities |
| API-05 | GET /films/{id} | Film page incl. demand and score | Public | films, show\_times, pledges |
| API-06 | POST /presaves | Pre-save a film | Fan | presaves |
| API-07 | GET /films/{id}/show-times?city= | Show times with progress | Public | show\_times |
| API-08 | POST /pledges | Create pledge, returns payment setup | Fan | pledges, payment\_methods |
| API-09 | DELETE /pledges/{id} | Cancel pledge | Fan (owner) | pledges |
| API-10 | GET /me/films | My films and statuses | Fan | pledges, tickets |
| API-11 | GET /tickets/{id} | Ticket and QR | Fan (holder) | tickets |
| API-12 | POST /tickets/{id}/transfers | Start transfer | Fan (holder) | transfers |
| API-13 | POST /transfers/{id}/accept | Accept transfer | Recipient | transfers, tickets, payments |
| API-14 | POST /checkins | Scan a ticket | Door staff | checkins, tickets |
| API-15 | POST /campaigns | Create campaign | Distributor Approver | campaigns |
| API-16 | GET /campaigns/{id}/demand | Demand by city and show time | Distributor | pledges (aggregated) |
| API-17 | POST /show-times/{id}/book | Approve booking | Distributor Approver | show\_times |
| API-18 | POST /campaigns/{id}/messages | Message fans | Distributor Approver | messages |
| API-19 | GET /invoices | Billing | Distributor Owner | invoices |
| API-20 | PUT /cinemas/{id}/rules | Screening rules | Cinema Manager | screening\_rules |
| API-21 | POST /screening-requests/{id}/offers | Offer times | Cinema Manager | show\_times |
| API-22 | POST /hire-slots | Open private hire slot | Cinema Manager | hire\_slots |
| API-23 | POST /hire-bookings | Request a hire | Creator | hire\_bookings |
| API-24 | PUT /hire-bookings/{id}/tiers | Set tiers and codes | Creator | price\_tiers, promo\_codes |
| API-25 | POST /hire-bookings/{id}/orders | Buy creator tickets | Fan | creator\_orders, payments, tickets |
| API-26 | POST /hire-bookings/{id}/hand-back | Return unsold seats | Creator | hire\_bookings |
| API-27 | GET /me/referrals | Referral status | Fan | referrals, credits |
| API-28 | POST /admin/refunds | Refund | Admin | payments, audit\_log |
| API-29 | PUT /admin/prices | Prices and fees | Admin | settings |
| API-30 | POST /webhooks/payments | Payment events | Provider signature | payments, pledges |
| API-31 | POST /webhooks/whatsapp | Delivery and replies | Meta signature | messages |
| API-32 | GET /forecasts?film= | Forecast (after launch) | Distributor | forecasts |
| API-33 | PUT /me/agent (v2) | Agent rules | Fan | agent\_rules |

**Example: API-08 create pledge**

```json
POST /v1/pledges
{ "show_time_id": "7b1c…", "seats": 2, "promo_code": "AYESHA10", "use_credit": true }

201 Created
{ "pledge_id": "p_91f…", "status": "pending_card",
  "price": { "seats_total": 2400, "booking_fee": 200, "discount": 240, "credit": 200, "total_if_booked": 2160, "currency": "GBP" },
  "payment_setup": { "provider": "tbd", "client_secret": "seti_…" },
  "target": { "seats": 190, "pledged": 112, "deadline": "2026-12-05T23:59:00Z" } }

409 Conflict  { "error": "seat_limit", "message": "Up to 6 seats per show time" }
422 Unprocessable  { "error": "city_closed", "message": "Pledges are not open in this city" }
```

**Example: API-12 start transfer**

```json
POST /v1/tickets/t_55a…/transfers
{ "seats": 1, "mode": "face_value", "to_phone": "+447700900218" }

201 Created
{ "transfer_id": "tr_08d…", "status": "pending", "ticket_status": "paused", "expires_at": "2026-12-18T17:30:00Z" }

409 Conflict  { "error": "already_transferred" }
```

Amounts in the examples are illustrative, not decided prices.

## 4.4 Third-party integrations

| Integration | Business purpose | Data exchanged | Auth | Webhooks | Error handling | Security | Testing |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Payment provider (Stripe-style) | Save cards, charge on booking, refunds, payouts, invoices | Customer ref, payment method ref, amounts, statuses | Secret API key (server only) | Payment and payout events | Idempotency keys; retries; bank-confirm flow | No card data stored; webhook signatures | Test mode, test cards incl. confirmation-required cards |
| WhatsApp Business Platform | Sign-in codes, alerts, agent chat | Phone number, template name, variables, delivery status, replies | System user token | Delivery and inbound messages | Fall back to SMS for codes; queue retries | Opt-in record; signature check | Sandbox number; template approval in advance |
| SMS provider (e.g. Twilio Verify) | Code fallback | Phone, code | API key | Status | Rate limits | Fraud limits per number | Test numbers |
| Email (Resend or SendGrid) | Business emails, invoices | Email, template, variables | API key | Bounces | Suppression list | SPF, DKIM, DMARC | Staging domain |
| Object storage (R2, S3 or GCS) | Posters, statements, invoices | Files | Service credentials | None | Signed URLs | Private buckets | Upload tests |
| PostHog | Funnels and product analytics | Events after consent | Project key | None | Drop if no consent | No phone or card data | Consent tests |
| Sentry | Error tracking | Stack traces | DSN | None | n/a | Scrub personal data | Release tagging |
| YouTube Data API, Google Trends | Forecast inputs (after launch) | Public view counts, search interest | API key | None | Skip a day if unavailable | Terms check first (MI-15) | Snapshot tests |
| LLM API (v2 agent, message sorting) | Understand fan messages, draft replies | Message text | API key | None | Human fallback | No card data sent | Prompt and tool-call tests |

# 5. UI/UX and Functional Module Specifications

The interface is already designed: 80 clickable screens on the FirstShow screens canvas and a FirstShow design system. This tab gives every page an ID, sets the rules every page follows, and breaks the product into buildable modules.

## 5.1 Sitemap

```mermaid
flowchart TD
  Web[Public website] --> Home[Home EN / UR / HI / PA]
  Web --> Biz[For distributors] --> Signup[Sign up]
  Web --> Help[Help] & Legal[Legal] & Cookies[Cookie choices] & Record[Forecast record] & Index[Demand Index]
  Fan[Fan app] --> Discover --> Film[Film page] --> Times[Show times] --> Verify --> Pledge --> Payment --> Pledged
  Fan --> MyFilms[My films] --> Ticket --> Transfer
  Fan --> Account --> Alerts[Alert settings] & Refer[Invite friends] & Agent[Day One Agent v2]
  Dist[Distributor] --> Demand & Forecast & Campaigns & Screenings & Creators & Tests & Billing & DSettings[Team and settings]
  Cin[Cinema] --> Requests & Hire[Private hire] & Rules[Screening rules] & Booked[Booked and payouts] & CheckIn[Door check-in]
  Cre[Creator] --> MyCampaigns[My campaigns] & Screenings2[Screenings] & Codes[Codes and referrals] & Payouts
  Adm[Admin] --> ACampaigns[Campaigns] & AFilms[Films] & AFans[Fans] & Flags[Flagged pledges] & ARefs[Referrals] & Prices[Prices and fees] & AForecast[Forecasts] & Templates[Alerts]
```

## 5.2 Page inventory

| Page ID | Page | Design file | Users | Device |
| --- | --- | --- | --- | --- |
| WEB-01 | Home (English) | Home | Public | Desktop + mobile |
| WEB-02 | Home (Urdu, RTL) | HomeUrdu | Public | Desktop + mobile |
| WEB-03 | Home (Hindi) | HomeHindi | Public | Desktop + mobile |
| WEB-04 | Home (Punjabi, both scripts) | HomePunjabi | Public | Desktop + mobile |
| WEB-05 | For distributors | Business | Public | Desktop |
| WEB-06 | Business sign up | Signup | Business | Desktop |
| WEB-07 | Legal | Legal | Public | Both |
| WEB-08 | Help centre | Help | Public | Both |
| WEB-09 | Cookie choices | Cookies | Public | Both |
| WEB-10 | Share previews | SharePreview | Public | Both |
| WEB-11 | Forecast record | Record | Public | Desktop |
| WEB-12 | Demand Index | Index | Public | Desktop |
| FAN-01 | Discover | Main | Fan | Mobile |
| FAN-02 | Film page | Film | Fan | Mobile |
| FAN-03 | Show times | ShowTimes | Fan | Mobile |
| FAN-04 | Pre-save and verify | Verify | Fan | Mobile |
| FAN-05 | Sign in | SignIn | Fan | Mobile |
| FAN-06 | Pledge seats | Pledge | Fan | Mobile |
| FAN-07 | Payment (save card) | Payment | Fan | Mobile |
| FAN-08 | Pledged and share | Confirmed | Fan | Mobile |
| FAN-09 | Ticket | Ticket | Fan | Mobile |
| FAN-10 | My films | MyFilms | Fan | Mobile |
| FAN-11 | Target missed | Missed | Fan | Mobile |
| FAN-12 | Show moved or cancelled | Cancelled | Fan | Mobile |
| FAN-13 | After the show | AfterShow | Fan | Mobile |
| FAN-14 | Account | Account | Fan | Mobile |
| FAN-15 | Alert settings | AlertSettings | Fan | Mobile |
| FAN-16 | WhatsApp alerts | Alerts | Fan | Mobile |
| FAN-17 | Prediction game | Predict | Fan | Mobile |
| FAN-18 | Leaderboard | Leaderboard | Fan | Mobile |
| FAN-19 | Group plans | GroupPlan | Fan | Mobile |
| FAN-20 | Calendar | Calendar | Fan | Mobile |
| FAN-21 | Problems (code, card, bank, empty city) | Problems | Fan | Mobile |
| FAN-22 | Invite friends | Refer | Fan | Mobile |
| FAN-23 | Transfer a ticket | Transfer | Fan | Mobile |
| FAN-24 | Accept a ticket | AcceptTicket | Friend | Mobile |
| FAN-25 | Creator screening tickets | CreatorScreeningFan | Fan | Mobile |
| FAN-26 | Film page (Urdu) | FilmUrdu | Fan | Mobile |
| FAN-27 | Pledge (Urdu) | PledgeUrdu | Fan | Mobile |
| FAN-28 | Ticket (Urdu) | TicketUrdu | Fan | Mobile |
| FAN-29 | My films (Urdu) | MyFilmsUrdu | Fan | Mobile |
| FAN-30 | Day One Agent rules (v2) | AgentSetup | Fan | Mobile |
| FAN-31 | Day One Agent log (v2) | AgentLog | Fan | Mobile |
| FAN-32 | Day One Agent on WhatsApp (v2) | AgentChat | Fan | Mobile |
| DST-01 | Demand map | Demand | Distributor | Desktop |
| DST-02 | Forecast | Forecast | Distributor | Desktop |
| DST-03 | Book from forecast | Book | Distributor | Desktop |
| DST-04 | Create campaign | Campaign | Distributor | Desktop |
| DST-05 | Approve screening | Screening | Distributor | Desktop |
| DST-06 | Message fans | Message | Distributor | Desktop |
| DST-07 | Creator rankings | CreatorRank | Distributor | Desktop |
| DST-08 | Trailer and poster tests | TrailerTest | Distributor | Desktop |
| DST-09 | Billing | Billing | Distributor | Desktop |
| DST-10 | Inbox (also cinema) | Inbox | Distributor, cinema | Desktop |
| DST-11 | Team and settings | SettingsDistributor | Distributor | Desktop |
| CIN-01 | Screening requests | Cinema | Cinema | Desktop |
| CIN-02 | Screening rules | CinemaRules | Cinema | Desktop |
| CIN-03 | Booked and payouts | CinemaBooked | Cinema | Desktop |
| CIN-04 | Private hire | CinemaHire | Cinema | Desktop |
| CIN-05 | Door check-in | CheckIn | Door staff | Mobile |
| CIN-06 | Team and settings | SettingsCinema | Cinema | Desktop |
| CRE-01 | My campaigns | Creator | Creator | Desktop |
| CRE-02 | Codes and referrals | CreatorReferrals | Creator | Desktop |
| CRE-03 | Payouts | CreatorPayouts | Creator | Desktop |
| CRE-04 | Hire a screen | CreatorBook | Creator | Desktop |
| CRE-05 | Prices, codes, promotion | CreatorPricing | Creator | Desktop |
| CRE-06 | Screening sales | CreatorSales | Creator | Desktop |
| ADM-01 | Campaigns | Admin | Admin | Desktop |
| ADM-02 | Films and rights | AdminFilms | Admin | Desktop |
| ADM-03 | Fans | AdminFans | Admin | Desktop |
| ADM-04 | Fan record | AdminFan | Admin | Desktop |
| ADM-05 | Flagged pledges | AdminFlags | Admin | Desktop |
| ADM-06 | Referrals | AdminReferrals | Admin | Desktop |
| ADM-07 | Prices and fees | AdminPrices | Admin | Desktop |
| ADM-08 | Forecast accuracy and inputs | ForecastAdmin | Admin | Desktop |
| ADM-09 | Alert templates | Templates | Admin | Desktop |
| REF-01 | Email layouts | Emails | Design reference | Email |
| REF-02 | System states | SystemStates | All | Mobile |
| REF-03 | Logo | Logo | Design reference | n/a |
| REF-04 | Launch checklist | LaunchChecklist | PM | Desktop |

## 5.3 Rules for every page

| Area | Requirement |
| --- | --- |
| Layout | Fan pages designed at 390 × 844 with 20px side padding; dashboards use a 1216px column inside 32px padding and wrap columns on narrow windows |
| Navigation | Fan bottom nav: Discover, My films, Tickets. Business: top nav per role with inbox bell and organisation name linking to settings |
| Forms | Visible labels; phone as tel input; codes with one-time-code autocomplete; money as decimal input; inline errors that say how to fix; card fields hosted by the payment provider |
| Loading | Skeleton blocks matching the real layout, shown after 300 ms |
| Empty | Every list has an empty state with a next step (for example “Tell me when a film opens here”) |
| Errors | Not found, something went wrong (with reference code), offline (ticket still works), session expired |
| Feedback | One polite live region; toasts for confirmations; in-page notices for problems |
| Accessibility | WCAG 2.2 AA target; 44px tap targets; 4.5:1 text contrast; roles on switches, tabs and chips; RTL mirroring of direction icons |
| Design system | FirstShow design system: dark night ground, one amber brand colour, Space Grotesk headings, Inter body, Noto fonts for Urdu, Hindi, Gurmukhi; status pills always with words |

## 5.4 Functional modules

User stories are in the separate FirstShow user stories and lifecycles doc; requirement, API and test IDs refer to the SRS, Database and QA tabs.

| Module | Purpose | Features | Requirements | APIs | Main tables | Depends on | Tests |
| --- | --- | --- | --- | --- | --- | --- | --- |
| M01 Accounts | Sign-in, roles, teams | WhatsApp code, magic link, two-step, roles, sessions | FR-AUTH-01–04 | API-01–03 | users, memberships | WhatsApp, email | TC-01–04 |
| M02 Catalogue | Films and discovery | Discover, film page, pre-save, filters | FR-FILM-01–03 | API-04–07 | films, presaves | M01, M10 | TC-05–07 |
| M03 Pledges | Show-time pledges | Targets, seats, cancel, deadlines | FR-PLG-01–05 | API-07–09 | pledges, show\_times | M02, M04, M09 | TC-08–12 |
| M04 Payments | Money in and out | Save card, charge, bank confirm, refunds, payouts | FR-PAY-01–05 | API-08, 28, 30 | payments, payouts | Payment provider | TC-13–17 |
| M05 Booking | Screenings | Requests, offers, approval, move or cancel | FR-BKG-01–04 | API-17, 21 | show\_times | M03, M06 | TC-18–20 |
| M06 Cinema | Venue tools | Rules, booked list, statements, hire slots | FR-CIN-01–03 | API-20–22 | screening\_rules, hire\_slots | M01 | TC-21–22 |
| M07 Tickets | Entry | Ticket, QR, check-in, transfer | FR-TKT-01–04 | API-11–14 | tickets, transfers, checkins | M04 | TC-23–26 |
| M08 Distributor | Campaigns and billing | Campaign, demand, messages, billing, rankings | FR-DST-01–06 | API-15–19 | campaigns, invoices | M01, M10 | TC-27–29 |
| M09 Notifications | Messages | WhatsApp templates, email, inbox, quiet hours | FR-NOT-01–03 | API-31 | messages | WhatsApp, email | TC-30 |
| M10 Admin | Operations | Films and rights, flags, fan record, prices, templates, data requests | FR-ADM-01–06 | API-28–29 | audit\_log, settings | All | TC-31–33 |
| M11 Creators | Promotion | Links, codes, discount split, invites, payouts | FR-CRE-01–04 | API-24 | creators, promo\_codes | M04 | TC-34 |
| M12 Creator screenings | Hire and sell | Hire, tiers, codes, instant tickets, hand-back | FR-CSC-01–05 | API-22–26 | hire\_bookings, price\_tiers | M04, M06, M07 | TC-35–37 |
| M13 Referrals | Growth | Invite, credit, fraud review | FR-REF-01–02 | API-27 | referrals, credits | M04 | TC-38 |
| M14 Data and forecast | Demand and prediction | Demand so far, snapshots, forecast, record, index | FR-DAT-01–04 | API-16, 32 | feature\_snapshots, forecasts | M03, M07 | TC-39–40 |
| M15 Languages | Localisation | Translations, RTL, numerals | FR-I18N-01 | n/a | n/a | All UI | TC-41 |
| M16 Day One Agent (v2) | Auto-pledging | Rules, caps, undo, log, chat | FR-AGT-01–02 | API-33 | agent\_rules, agent\_actions | M03, M09 | Defined in v2 |

# 6. Project Management Plan and WBS

The project runs as an Agile-Hybrid plan: fixed phases with sign-off gates around three two-week development sprints. Dates below come from the launch plan agreed in November and must be re-baselined against real progress (CF-07); effort is estimated separately in the Roadmap tab.

## 6.1 Phases, deliverables and milestones

| Phase | Deliverables | Gate (milestone) | Planned date |
| --- | --- | --- | --- |
| P1 Planning and feasibility | Pledge test results, company and payment setup, MVP scope and budget | M1 Go or no-go | 11 Dec 2026 |
| P2 Requirements | Signed SRS, user stories with acceptance criteria, partner needs, compliance list | M2 Requirements sign-off | 22 Dec 2026 |
| P3 Design | Design QA, architecture, data model, API contracts, security design | M3 Design sign-off | 8 Jan 2027 |
| P4 Development | Sprint 1–3 increments | M4 Code freeze | 12 Feb 2027 |
| P5 Testing and QA | Test plan, automated tests, system and security tests, UAT | M5 UAT sign-off | 19 Feb 2027 |
| P6 Deployment | Live payments, approved WhatsApp templates, production setup | M6 Go-live | 23 Feb 2027 |
| P7 Maintenance | Hypercare, Eid support, retrospective, v2 backlog | M7 Hypercare ends | 9 Mar 2027 |

## 6.2 Work breakdown structure

| WBS ID | Task | Depends on | Owner role |
| --- | --- | --- | --- |
| 1.1 | Run one-week pledge test and report results | — | PM, Frontend |
| 1.2 | Register UK company, bank account, ICO | — | Founder |
| 1.3 | Choose and open payment provider account | 1.2 | Founder, Tech Lead |
| 1.4 | Confirm MVP scope and budget (CF-01) | 1.1 | PM |
| 2.1 | Convert 80 screens into user stories with acceptance criteria | 1.4 | PM, BA |
| 2.2 | Interview first distributor, two cinemas, three creators | 1.4 | PM |
| 2.3 | Compliance requirements: privacy, cookies, WhatsApp opt-in, ad labelling, pledge terms | 1.4 | PM, Legal |
| 2.4 | Prices and fees decision (MI-02 to MI-04) | 2.2 | Founder |
| 3.1 | Design QA of canvas against the design system | 2.1 | Designer |
| 3.2 | Architecture and data model | 2.1 | Tech Lead |
| 3.3 | API contracts (OpenAPI) and security design | 3.2 | Tech Lead, Backend |
| 3.4 | Repository, environments, CI pipeline | 3.2 | DevOps |
| 4.1 | Sprint 1: sign-in, films, discover, pre-save, pledge (no charge), admin films and rights | 3.3, 3.4 | Dev team |
| 4.2 | Sprint 2: saved cards, charging, bank confirm, refunds, booking, cinema rules and offers, tickets, check-in, distributor demand and billing, inbox | 4.1, 1.3 | Dev team |
| 4.3 | Sprint 3: creator links and codes, creator screenings, referrals, transfers, Urdu screens, WhatsApp templates, admin fan record and prices | 4.2 | Dev team |
| 4.4 | Analytics, logging, monitoring | 3.4 | DevOps |
| 5.1 | Test plan and test cases | 2.1 | QA |
| 5.2 | Automated tests per sprint | 4.1 | QA, Dev team |
| 5.3 | Payment, security and load testing | 4.3 | QA, Tech Lead |
| 5.4 | UAT with partners and 20 fans | 5.3 | PM, QA |
| 6.1 | WhatsApp template approval in all languages | 2.3, translations | PM |
| 6.2 | Payment provider live-mode review | 1.3 | Founder |
| 6.3 | Production setup, backups, monitoring | 4.4 | DevOps |
| 6.4 | Go-live and first Eid campaigns | 5.4, 6.1–6.3 | PM |
| 7.1 | Hypercare and bug fixes (2 weeks) | 6.4 | Dev team |
| 7.2 | Eid screenings support | 6.4 | Support, PM |
| 7.3 | Retrospective and v2 backlog (forecast, trailer tests, Day One Agent) | 7.1 | PM |

## 6.3 Resources and responsibilities

Team members are TBD – Requires Stakeholder Confirmation (MI-08). The minimum team that fits this scope (assumption):

| Role | Allocation (assumed) | Responsible for |
| --- | --- | --- |
| Project Manager / Product Owner (Ahsan) | Part time | Scope, backlog, partners, sign-offs, reporting |
| Tech Lead (full-stack) | Full time | Architecture, code reviews, payments, security |
| Frontend developer | Full time | Fan app, dashboards, languages |
| Backend developer | Full time | API, jobs, integrations |
| QA engineer | Full time from Sprint 1 | Test plan, automation, UAT |
| Designer | Part time | Design QA, new states |
| DevOps | Part time (or Tech Lead) | Environments, CI/CD, monitoring |
| Legal adviser | As needed | Terms, privacy, compliance |
| Native-speaker reviewers | As needed | Urdu, Hindi, Punjabi review |

**RACI for key deliverables** (R responsible, A accountable, C consulted, I informed)

| Deliverable | PM | Tech Lead | Devs | QA | Designer | Founder/Legal |
| --- | --- | --- | --- | --- | --- | --- |
| SRS and stories | A/R | C | C | C | C | I |
| Architecture | C | A/R | C | I | I | I |
| Sprint increments | A | R | R | C | C | I |
| Test plan and UAT | A | C | C | R | I | I |
| Payments go-live | C | R | R | R | I | A |
| Legal texts | R | I | I | I | I | A |
| Go-live | A/R | R | R | R | I | C |

## 6.4 Communication plan

| Meeting or report | Who | When | Output |
| --- | --- | --- | --- |
| Daily standup (15 min) | Dev team, QA, PM | Every working day | Blockers list |
| Sprint planning | Team | Start of each sprint | Sprint backlog |
| Sprint review and demo | Team + partners when useful | End of each sprint | Accepted stories |
| Retrospective | Team | End of each sprint | Actions |
| Weekly status report | PM → stakeholders | Fridays | Status report (Release tab template) |
| Partner check-in | PM + distributor, cinemas | Every 2 weeks | Feedback, decisions |
| Risk review | PM, Tech Lead | Weekly | Updated risk register |

## 6.5 Change, scope, issue and stakeholder management

- **Scope baseline:** the SRS and page inventory at M2. Anything else is a change request.
- **Change requests:** logged with ID (CHG-nn), reason, effect on scope, time and cost; the PM approves small changes, the founder approves anything that moves a milestone.
- **Issues:** tracked in the same board as stories with severity; blockers raised in standup the same day.
- **Stakeholders:** distributors and cinemas get a sprint demo every two weeks; investors get a monthly update; fans are reached through the UAT group of 20.

## 6.6 Decision log

| ID | Decision | Date | Decided by |
| --- | --- | --- | --- |
| DEC-01 | Pivot from movies.live content to a demand platform named FirstShow | Nov 2026 | Founder |
| DEC-02 | Website first, no native app | Nov 2026 | Founder |
| DEC-03 | Save card and charge on booking, no card holds | Nov 2026 | Founder |
| DEC-04 | Low scores private before release; ranges not verdicts | Nov 2026 | Founder |
| DEC-05 | Forecast staged: measured demand, then rate, then gradient-boosted model | Nov 2026 | Founder |
| DEC-06 | Ticket transfers free or at face value, once | 18 Nov 2026 | Founder |
| DEC-07 | Creator screenings via private hire at a cinema minimum | 18 Nov 2026 | Founder |
| DEC-08 | Go-live target 23 Feb 2027, ahead of Eid | 18 Nov 2026 | Founder |
| DEC-09 | Day One Agent planned for v2 | 20 Dec 2026 | Founder |

# 7. Agile Scrum and Development Roadmap

Development runs in two-week sprints with a fixed Definition of Ready and Definition of Done; the roadmap gives effort estimates, kept apart from calendar dates, so they can be re-planned once the team is known.

## 7.1 Scrum setup

| Item | Setup |
| --- | --- |
| Product Owner | Ahsan (owns the backlog and priorities) |
| Scrum Master | Ahsan or the Tech Lead (TBD) |
| Development team | Tech Lead, frontend, backend, QA, part-time designer (TBD) |
| Sprint length | 2 weeks |
| Planning | First day, 2 hours: pick stories that meet the Definition of Ready up to recent velocity |
| Standup | Daily, 15 minutes: done, next, blocked |
| Review | Last day, 1 hour: demo to PM and partners; accept or reject each story |
| Retrospective | Last day, 45 minutes: one or two actions carried into the next sprint |
| Story points | Fibonacci 1, 2, 3, 5, 8, 13; anything above 8 is split |
| Velocity | Points accepted per sprint, averaged over the last three; Sprint 1 planned at 30 points for 3 developers (assumption) |
| Tool | Jira, Linear or GitHub Projects (TBD) |

**Definition of Ready:** the story has a role, goal and reason; acceptance criteria; the linked design screen; API and data needs noted; dependencies cleared; estimated by the team.

**Definition of Done:** code reviewed and merged; unit and API tests pass in CI; acceptance criteria verified by QA on staging; matches the design screen and design system; accessible (labels, contrast, 44px targets); translations keys added; logs and errors handled; no open P1 or P2 bugs; product owner accepted in review.

**Bug priority**

| Priority | Meaning | Fix by |
| --- | --- | --- |
| P1 Critical | Money moves wrongly, data leak, site down, check-in fails | Immediately; hotfix |
| P2 High | A core flow blocked with no workaround | Within the sprint |
| P3 Medium | Flow works with a workaround; wrong text | Next sprint |
| P4 Low | Cosmetic | Backlog |

## 7.2 Sample sprint structure

| Sprint | Goal | Sample backlog (points) | Demo at review |
| --- | --- | --- | --- |
| Sprint 0 (setup) | Ready to build | Repo, CI, environments (5); design tokens in Tailwind (3); OpenAPI skeleton (3); database migrations base (3) | Empty app deployed to staging |
| Sprint 1 | A fan can find a film and pledge (no charge) | WhatsApp code sign-in (8); discover and filters (5); film page with demand so far (5); show times (3); pledge with seats (5); admin films and rights (5); CSV export (2) | Fan pledges for a test film; admin opens a city |
| Sprint 2 | Money and booking work end to end | Save card (8); charge on booking job (8); bank confirmation (5); refunds (3); cinema rules and offers (8); booking approval (5); ticket and QR (5); check-in (5); billing (5) | Target reached, cards charged in test mode, ticket scanned |
| Sprint 3 | Growth and creators | Creator links and codes (5); creator hire and tiers (13 → split); creator ticket purchase (5); referrals (5); transfers (8); Urdu screens (5); WhatsApp templates (3); admin fan record (5); prices screen (3) | Creator screening sold; ticket transferred; Urdu flow |

## 7.3 Development roadmap

Estimates are in person-days for the assumed team in the Project plan tab. They are not deadlines; refine them in Sprint 0.

| Phase | Main tasks | Deliverables | Roles | Depends on | Effort (estimate) | Done when |
| --- | --- | --- | --- | --- | --- | --- |
| 1 Discovery and requirements | Pledge test, interviews, stories, compliance list | Signed SRS and backlog | PM, BA | — | 10–15 days | M2 signed |
| 2 UI/UX design | Design QA, missing states, handoff | Final screens and design system | Designer | 1 | 5–8 days (80 screens already designed) | Designer and PM sign off |
| 3 Architecture and database | Architecture, data model, OpenAPI, security design | SDD, ERD, API contracts | Tech Lead | 1 | 8–12 days | M3 signed |
| 4 Frontend | Fan app, dashboards, languages | Working UI on staging | Frontend | 2, 3 | 45–60 days | All pages in inventory pass their tests |
| 5 Backend | API, jobs, rules, admin | API on staging | Backend, Tech Lead | 3 | 45–60 days | All APIs covered by tests |
| 6 Integrations | Payments, WhatsApp, email, storage, analytics | Integrations in test mode | Backend | 5, accounts open | 15–20 days | End-to-end flows pass with test accounts |
| 7 Integration testing | System, payment, security, load tests | Test report | QA | 4–6 | 10–15 days | No P1 or P2 open |
| 8 UAT | Partners and 20 fans | UAT sign-off | PM, QA | 7 | 5 days | M5 signed |
| 9 Deployment | Live payments, templates, production | Live site | DevOps, Tech Lead | 8 | 3–5 days | Go-live checklist complete |
| 10 Maintenance | Hypercare, support, v2 backlog | Stable release, retro | Team | 9 | 2 weeks, then ongoing | Hypercare exit criteria met |

**Assumptions:** 3 developers and 1 QA full time; designs are final; payment and WhatsApp accounts open before Sprint 2; partner availability for UAT. Phases 4 and 5 run in parallel inside the sprints, so total calendar time is shorter than the summed effort.

# 8. QA and Testing Documentation

Testing is weighted toward money and trust: every charge, refund, transfer and payout path is tested automatically before it can be released.

## 8.1 Test strategy

| Test type | What | Tools (recommended) | Owner | When |
| --- | --- | --- | --- | --- |
| Unit | Rules: targets, minimums, price caps, credit, limits | pytest, Vitest | Developers | Every commit |
| API | Every endpoint, permissions per role, error codes | pytest + HTTP client, schema checks against OpenAPI | Backend, QA | Every commit |
| Integration | Payment provider test mode, WhatsApp sandbox, email, storage | pytest with provider test keys | Backend, QA | Daily on staging |
| Functional / UI | Flows across pages | Playwright | QA | Every merge to main |
| Regression | Full Playwright and API suites | CI | QA | Before each release |
| Cross-browser | Chrome, Safari iOS, Samsung Internet, Edge, Firefox | BrowserStack or real devices | QA | Each sprint |
| Responsive | 360–430px phones; 1280px+ dashboards | Playwright viewports | QA | Each sprint |
| Accessibility | Labels, contrast, keyboard, screen reader on key flows | axe, manual VoiceOver and TalkBack | QA, Designer | Each sprint |
| Localisation | Urdu RTL layout, numerals, long Hindi and Punjabi strings | Manual + native reviewers | QA | Sprint 3 |
| Performance | Pledge burst (NFR-03), page speed (NFR-01) | k6, Lighthouse | QA, Tech Lead | Before UAT |
| Security | OWASP checks, auth, rate limits, webhook signatures | OWASP ZAP, manual review | Tech Lead | Before UAT |
| UAT | Real partners and 20 fans on staging with test payments | Scripts below | PM, QA | Phase 8 |

## 8.2 Test cases

Status starts as Not run for all cases.

| ID | Module | Scenario | Preconditions | Steps | Expected result | Pri | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TC-01 | M01 | Fan verifies WhatsApp number | New number | Enter number, enter received code | Signed in; one account per number | High | Not run |
| TC-02 | M01 | Wrong code lock-out | New number | Enter 5 wrong codes | Locked with message; resend later | High | Not run |
| TC-03 | M01 | Business two-step sign-in | Invited Approver | Open magic link, enter code | Signed in with Approver rights only | High | Not run |
| TC-04 | M01 | Remove team member | Owner signed in | Remove Viewer | Viewer signed out everywhere; Owner can’t remove last Owner | Medium | Not run |
| TC-05 | M02 | Discover by city and language | Films in Birmingham | Filter Urdu | Only Urdu films for Birmingham | Medium | Not run |
| TC-06 | M02 | Low score hidden | Film with score below threshold | Open film page | “Demand so far” shown, no score | High | Not run |
| TC-07 | M02 | Pre-save counted once | Verified fan | Pre-save same film twice | One pre-save; one billable fan | High | Not run |
| TC-08 | M03 | Pledge within seat limit | City open | Pledge 6 seats; try 7 | 6 accepted; 7 rejected with message | High | Not run |
| TC-09 | M03 | Target uses higher minimum | Cinema min 150, distributor min 190 | Open show time | Target shows 190 | High | Not run |
| TC-10 | M03 | Cancel before booking | Active pledge | Cancel | Pledge cancelled, card removed | Medium | Not run |
| TC-11 | M03 | Target missed | Deadline passes below target | Run deadline job | Nothing charged; cards removed; alternatives sent | High | Not run |
| TC-12 | M03 | Flagged pledge excluded | Pledge flagged | Check totals and invoice | Not in totals; not billed | High | Not run |
| TC-13 | M04 | Save card without charge | Pledge pending card | Enter test card | Card saved; no charge in provider dashboard | High | Not run |
| TC-14 | M04 | Charge on booking | Booked show, saved cards | Run charge job | Each pledge charged once (idempotent on retry) | High | Not run |
| TC-15 | M04 | Bank confirmation required | Card that needs confirmation | Run charge job | Fan messaged with deadline; seat released after deadline | High | Not run |
| TC-16 | M04 | Full refund on cancellation | Charged ticket | Cancel show | Full refund issued; fan messaged | High | Not run |
| TC-17 | M04 | Payout after show | Show held | Run payout job after set days | Correct amounts to cinema, distributor, creator | High | Not run |
| TC-18 | M05 | Offer below minimum blocked | Cinema rules set | Offer a time below the minimum | Offer rejected with reason | Medium | Not run |
| TC-19 | M05 | Only Approver books | Viewer signed in | Try to book | Action not available; API returns 403 | High | Not run |
| TC-20 | M05 | Show moved | Booked show | Move time | Fans choose new time or refund | High | Not run |
| TC-21 | M06 | Cinema minimum formula | Costs entered | Save rules | Minimum = (cost + normal earnings) ÷ (share + food profit) | High | Not run |
| TC-22 | M06 | Hire slot minimum enforced | Hire slot open | Creator requests below minimum | Request refused | Medium | Not run |
| TC-23 | M07 | Ticket works offline | Ticket issued | Turn off network, open ticket | QR shown | High | Not run |
| TC-24 | M07 | Check-in once | Valid ticket | Scan twice | First valid, second “already used” | High | Not run |
| TC-25 | M07 | Transfer at face value | Ticket, friend number | Transfer; friend pays | Friend gets new QR; sender refunded; old QR void | High | Not run |
| TC-26 | M07 | Transfer expires | Pending transfer | Wait 24 h (time travel in test) | Ticket returns; QR works | Medium | Not run |
| TC-27 | M08 | Campaign city needs rights | Campaign draft | Add city without rights | City cannot open | High | Not run |
| TC-28 | M08 | Demand hides fan contacts | Demand page | Export CSV | No phone numbers or names | High | Not run |
| TC-29 | M08 | Pilot not billed | First campaign, pilot on | Generate invoice | No per-fan charge | Medium | Not run |
| TC-30 | M09 | Quiet hours | Fan quiet hours 22:00–08:00 | Trigger alert at 23:00 | Sent at 08:00 | Medium | Not run |
| TC-31 | M10 | Refund needs reason | Admin on fan record | Refund without reason | Blocked; with reason, refund and audit entry | High | Not run |
| TC-32 | M10 | Prices apply to new campaigns only | Live campaign | Change booking fee | Live campaign keeps old fee | Medium | Not run |
| TC-33 | M10 | Data export and deletion | Fan request | Export, then delete | Export file; account deleted; open pledges cancelled | High | Not run |
| TC-34 | M11 | Creator code discount split | Code with half split | Fan pledges with code | Fan discount = half of per-ticket earnings | Medium | Not run |
| TC-35 | M12 | Price cap | Normal price set | Set tier above cap | Rejected with the highest allowed price | High | Not run |
| TC-36 | M12 | Missed final payment | Hire booked, due date passed | Run job | Cancelled; fans refunded; deposit to cinema | High | Not run |
| TC-37 | M12 | Hand back seats | Before 48 h | Hand back unsold | Seats return to cinema; sold tickets unchanged | Medium | Not run |
| TC-38 | M13 | Referral reward held for same card | Friend uses referrer’s card | Friend’s show charged | Reward held for review, not paid | High | Not run |
| TC-39 | M14 | Demand so far before 20 films | Fewer than 20 finished films | Open forecast page | Measured demand only, no prediction | Medium | Not run |
| TC-40 | M14 | Snapshot has no later data | Snapshot for date D | Inspect inputs | No value recorded after D | High | Not run |
| TC-41 | M15 | Urdu right-to-left | Language Urdu | Open fan flow | Layout mirrored, Urdu numerals, film title left-to-right | Medium | Not run |

## 8.3 UAT scripts

Partners and 20 fans run five scripts on staging with test cards: (1) fan pre-saves and pledges; (2) distributor opens a city and books when the target is met; (3) cinema sets rules, offers a time and checks fans in; (4) creator hires a screen and sells tickets with a code; (5) fan transfers a ticket to a friend. UAT passes when every script completes and no P1 or P2 bug is open.

# 9. DevOps, Deployment, Security and Compliance

Hosting and tools here are recommendations (see the SDD tab) unless marked confirmed; final choices are TBD – Requires Stakeholder Confirmation.

## 9.1 Environments

| Environment | Purpose | Data | Payments | Who deploys |
| --- | --- | --- | --- | --- |
| Local | Developer machines (Docker Compose: Postgres, Redis) | Seed data | Provider test keys | Developer |
| Development | Shared build of main branch | Seed data | Test keys | CI on merge |
| Staging | QA, UAT, demos; mirrors production | Anonymised or synthetic only | Test keys | CI on release tag, QA approves |
| Production | Live users | Real | Live keys | CI after manual approval (Tech Lead + PM) |

## 9.2 Branching and version control

- Trunk-based on GitHub: short-lived `feature/<ticket-id>-name` branches into `main` by pull request.
- Every pull request: one reviewer approval, passing CI, linked ticket. Two approvals for payment and auth code.
- Releases tagged `vMAJOR.MINOR.PATCH`; hotfixes on `hotfix/` branches from the tag, merged back to `main`.
- `main` is protected: no direct pushes, no force pushes.

## 9.3 CI/CD pipeline

```mermaid
flowchart LR
  PR[Pull request] --> Lint[Lint and type check] --> Unit[Unit and API tests] --> Build[Build images and web app] --> Scan[Dependency and secret scan]
  Scan --> Merge{Merged to main?}
  Merge -- yes --> Dev[Deploy to development] --> E2E[Playwright suite]
  E2E --> Tag{Release tag?}
  Tag -- yes --> Staging[Deploy to staging] --> Migrate[Run migrations] --> Smoke[Smoke tests] --> Approve{Manual approval}
  Approve -- yes --> Prod[Deploy to production] --> Health[Health checks] --> Done[Release notes]
  Health -- fail --> Rollback[Roll back to previous revision]
```

**Build and deploy:** the web app builds on Vercel; the API and Celery workers build as Docker images pushed to a container registry and deployed to Cloud Run (recommended). Each deploy is a new revision, so traffic can move back instantly.

## 9.4 Configuration and secrets

| Variable (names only) | Used by | Stored in |
| --- | --- | --- |
| DATABASE\_URL | API, workers | Secret manager |
| REDIS\_URL | API, workers | Secret manager |
| PAYMENT\_SECRET\_KEY, PAYMENT\_WEBHOOK\_SECRET | API | Secret manager |
| WHATSAPP\_TOKEN, WHATSAPP\_PHONE\_ID | Workers | Secret manager |
| EMAIL\_API\_KEY | Workers | Secret manager |
| JWT\_SIGNING\_KEY | API | Secret manager, rotated every 90 days |
| STORAGE\_BUCKET, STORAGE\_CREDENTIALS | API | Secret manager |
| SENTRY\_DSN, POSTHOG\_KEY | Web, API | Environment settings |
| NEXT\_PUBLIC\_API\_URL, NEXT\_PUBLIC\_PAYMENT\_KEY | Web | Vercel environment (public values only) |

Rules: no secret in code, logs or tickets; separate keys per environment; access to production secrets limited to Tech Lead and DevOps; secret scanning in CI blocks leaked keys.

## 9.5 Database, backup and rollback

- **Migrations:** Alembic, run as a separate deploy step before the new code takes traffic. Migrations must be backward compatible (add first, remove in a later release).
- **Backups:** managed PostgreSQL with point-in-time recovery (7 days minimum, recommended 30) plus a daily snapshot copied to another region. Restore tested once before go-live and quarterly after.
- **Targets (recommended):** recovery point 15 minutes or less, recovery time 4 hours or less.
- **Rollback:** move traffic back to the previous Cloud Run revision and Vercel deployment; if a migration must be undone, use its tested downgrade. Payment jobs are idempotent so replays after rollback never double-charge.

## 9.6 Monitoring and error tracking

| What | Tool (recommended) | Alert when |
| --- | --- | --- |
| Errors (web and API) | Sentry | New P1-type error, error rate above 1% for 5 minutes |
| Uptime | Uptime checks on home, API health, check-in | 2 failed checks in a row |
| Jobs | Celery metrics, dead-letter queue | Charge or deadline job fails or queue backs up |
| Payments | Provider dashboard + webhook failure alerts | Failed webhooks, unusual refund rate |
| Messages | WhatsApp delivery reports | Delivery rate below 90% |
| Product | PostHog | Weekly review, no paging |
| Infrastructure | Cloud provider metrics | CPU or memory above 80% for 10 minutes, database storage above 80% |

Alerts go to an on-call channel; the person on call is TBD – Requires Stakeholder Confirmation.

## 9.7 Server and network configuration

Cloudflare in front of everything (DNS, TLS, web application firewall, rate limiting). API on Cloud Run with minimum 1 instance in production to avoid cold starts at peak release times; autoscaling to a set maximum. Database and Redis on private networking only. All traffic HTTPS with HSTS.

## 9.8 Security

| Area | Control |
| --- | --- |
| Authentication | WhatsApp one-time codes; business magic link plus two-step; short-lived access tokens, refresh tokens in HTTP-only secure cookies |
| Authorisation | Role checks on every endpoint (see SRS role matrix); organisation scoping on every query |
| Payments | Card details never touch FirstShow servers (provider-hosted fields, PCI DSS SAQ A scope); webhook signatures verified |
| Input and output | Schema validation on all input; parameterised queries via the ORM; output encoding; content security policy |
| Abuse | Rate limits per IP and per number; one account per verified number; flagged-pledge review; referral fraud checks |
| Data protection | Encryption in transit and at rest; personal data minimised; fan contact details never shared with distributors |
| Audit | Audit log for refunds, price changes, role changes, data requests |
| Testing | OWASP Top 10 review and ZAP scan before go-live; dependency scanning in CI |

## 9.9 Compliance

| Requirement | What it means for FirstShow | Status |
| --- | --- | --- |
| UK GDPR and Data Protection Act 2018 | Lawful basis, privacy notice, data requests within one month, ICO registration | Required; legal review TBD |
| PECR cookies | Consent before non-essential cookies (cookie choices page designed) | Required |
| WhatsApp Business policy | Opt-in, approved templates, opt-out | Required |
| Consumer law and pledge terms | Clear terms on when cards are charged and refunds | Legal review TBD |
| Advertising rules | Creator promotions labelled as ads | Required |
| PCI DSS | Provider-hosted card fields only | Required |
| Pakistan entity and payments | Company and provider setup (CF-08) | TBD – Requires Stakeholder Confirmation |

# 10. Risk Register and Requirement Traceability Matrix

Severity = probability × impact on a 1–3 scale (High 6–9, Medium 3–4, Low 1–2). Owners are roles until the team is confirmed.

## 10.1 Risk register

| ID | Risk | Category | Prob. | Impact | Severity | Mitigation | Contingency | Owner |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RSK-01 | Fans pledge but too few convert to paid tickets | Business | 2 | 3 | High (6) | Pledge test before build; saved card at pledge; clear terms | Raise targets cautiously; partner with creators for guaranteed groups | PM |
| RSK-02 | No distributor signs up before launch | Business | 2 | 3 | High (6) | Pilot with free first campaign; demand evidence from test | Run creator screenings first; approach cinemas directly | Founder |
| RSK-03 | Payment provider cannot serve the company setup | Legal / technical | 2 | 3 | High (6) | Register UK company early (CF-08) | Alternative provider (Adyen, Checkout.com) | Founder |
| RSK-04 | Saved cards fail at charge time (expired, bank confirmation) | Technical | 3 | 2 | High (6) | Bank-confirmation flow with deadline; reminders | Waitlist fills released seats | Tech Lead |
| RSK-05 | WhatsApp templates rejected or delayed | Technical | 2 | 2 | Medium (4) | Submit early in all languages; follow policy | Email and SMS fallback | PM |
| RSK-06 | Scope too large for the Eid date | Schedule | 3 | 3 | High (9) | Phase features (CF-01); MoSCoW; re-baseline (CF-07) | Launch Must-haves only; move Shoulds to v1.1 | PM |
| RSK-07 | Team not hired or not available | Resource | 2 | 3 | High (6) | Confirm team (MI-08) in planning | Agency or contractors | Founder |
| RSK-08 | Release clash or film delay moves shows | Business | 2 | 2 | Medium (4) | Move/cancel flow with full refunds | Offer fans alternatives | PM |
| RSK-09 | Fake pledges or referral fraud | Security | 2 | 2 | Medium (4) | One number per account; flags; held rewards | Manual review; ban | Admin |
| RSK-10 | Data breach | Security | 1 | 3 | Medium (3) | Security controls in DevOps tab; pen test | Incident plan, ICO report within 72 h | Tech Lead |
| RSK-11 | Forecast wrong and damages trust | Reputation | 2 | 2 | Medium (4) | Ranges only; public record including misses; low scores private | Pause public scores | PM |
| RSK-12 | Cinema minimum set too high, targets never met | Business | 2 | 2 | Medium (4) | Show formula transparently; smaller screens | Negotiate partial-screen times | PM |
| RSK-13 | Translations wrong or offensive | Quality | 2 | 2 | Medium (4) | Native reviewers per language | Fix within one day; fall back to English | PM |
| RSK-14 | Load spike at release kills pledging | Technical | 2 | 3 | High (6) | Load test (NFR-03); autoscaling; queue writes | Waiting-room page | Tech Lead |
| RSK-15 | Film rights unclear for a city | Legal | 2 | 3 | High (6) | Rights check per city before it opens | Close city, refund pledges | Admin |
| RSK-16 | Using YouTube or Google Trends data breaks their terms | Legal | 2 | 2 | Medium (4) | Terms check before use | Drop those inputs | Tech Lead |

## 10.2 Requirement traceability matrix

One row per business requirement; IDs refer to the BRD, SRS, modules, user stories doc, WBS, API, data and QA tabs. Acceptance column states the measurable check.

| BR | Functional requirements | Module | Stories (stories doc) | WBS task | API | Tables | Test cases | Acceptance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BR-01 Fans show demand before release | FR-FILM-01–03, FR-PLG-01 | M02, M03 | Fan: pre-save, pledge | 4.1 | API-04–08 | films, presaves, pledges | TC-05–08 | Verified fan pre-saves and pledges in under 2 minutes |
| BR-02 Show is booked only when target met | FR-PLG-02–05, FR-BKG-01–02 | M03, M05 | Distributor: book; Cinema: offer | 4.2 | API-09, 17, 21 | show\_times, pledges | TC-09, 11, 18, 19 | Booking blocked below target |
| BR-03 Charge only on booking | FR-PAY-01–04 | M04 | Fan: card saved, charged | 4.2 | API-08, 30 | payments | TC-13–16 | No charge before booking; each pledge charged once |
| BR-04 Cinemas never lose money | FR-CIN-01–02 | M06 | Cinema: rules | 4.2 | API-20 | screening\_rules | TC-18, 21 | Target ≥ cinema minimum |
| BR-05 Distributors pay for verified demand | FR-DST-01–05 | M08 | Distributor: campaign, billing | 4.2 | API-15–19 | campaigns, invoices | TC-27–29, 12 | Invoices count verified, unflagged fans only |
| BR-06 Creators bring fans and earn | FR-CRE-01–04 | M11 | Creator: link, code, payout | 4.3 | API-24 | creators, promo\_codes | TC-34, 17 | Earnings match attributed tickets |
| BR-07 Creators hire screens | FR-CSC-01–05 | M12 | Creator: hire, sell | 4.3 | API-22–26 | hire\_bookings, price\_tiers | TC-22, 35–37 | Price cap and deadlines enforced |
| BR-08 Fans can pass on tickets fairly | FR-TKT-03–04 | M07 | Fan: transfer | 4.3 | API-13–14 | transfers | TC-25–26 | No resale above face value |
| BR-09 Growth by referrals | FR-REF-01–02 | M13 | Fan: invite | 4.3 | API-27 | referrals, credits | TC-38 | Credits only after friend’s show charged |
| BR-10 Diaspora languages | FR-I18N-01 | M15 | All roles | 4.3 | n/a | n/a | TC-41 | All fan flows in EN, UR, HI, PA |
| BR-11 Smooth entry at the door | FR-TKT-01–02 | M07 | Door staff: check in | 4.2 | API-11–12 | tickets, checkins | TC-23–24 | Scan under 2 s, works offline |
| BR-12 Demand data and forecasts | FR-DAT-01–04 | M14 | Distributor: forecast | v2 backlog (7.3) | API-16, 32 | feature\_snapshots, forecasts | TC-39–40 | No leakage; ranges only |
| BR (ops) Safe operations | FR-ADM-01–06, FR-AUTH-01–04 | M01, M10 | Admin: flags, refunds | 4.1–4.3 | API-01–03, 28–29 | users, audit\_log | TC-01–04, 31–33 | Every money action audited |

Where a business requirement has no story row in the stories doc yet, the gap is TBD – Requires Stakeholder Confirmation at backlog refinement.

# 11. Release, Maintenance and Handover Plan

Go-live is planned (from the launch plan) for 23 February 2027, ahead of Eid; this date needs re-baselining (CF-07).

## 11.1 Release strategy and versioning

- **Soft launch:** staging UAT, then production open to the UAT fans and one distributor in one or two UK cities.
- **Public launch:** open further cities once two screenings have run end to end without a P1 issue.
- **Feature flags** for creator screenings, referrals, transfers and Urdu/Hindi/Punjabi so each can be turned off without a deploy.
- **Versioning:** semantic versions (v1.0.0 at launch). Patch = fixes, minor = new features behind flags, major = breaking API changes.
- **Release notes** for every version: what changed, any action for partners.

## 11.2 Deployment checklist

- [ ] All stories in release accepted; no open P1 or P2 bugs
- [ ] Regression, payment and security tests passed on staging
- [ ] Migrations tested on a copy of production data and reversible
- [ ] Production secrets set; live payment keys only in production
- [ ] Backups confirmed and restore tested
- [ ] Feature flags set for launch scope
- [ ] Release notes written; partners told of the window
- [ ] Rollback plan and on-call person confirmed

## 11.3 Go-live checklist

- [ ] Payment provider live mode approved; webhooks pointing at production
- [ ] WhatsApp templates approved in all launch languages
- [ ] Domain, TLS, Cloudflare rules and rate limits live
- [ ] Privacy notice, terms, pledge terms and cookie choices published
- [ ] ICO registration complete
- [ ] Monitoring, alerts and uptime checks on
- [ ] Support inbox and WhatsApp support number staffed
- [ ] Admin accounts created with two-step sign-in
- [ ] Launch campaigns, films and city rights loaded

## 11.4 Production validation (first hour)

A real £1 test pledge and charge with a team card, then refund; ticket shown and scanned at a partner cinema; WhatsApp and email received in each language; dashboards load for each role; error tracker and uptime show green.

## 11.5 Incident management

| Severity | Example | Response | Update cadence |
| --- | --- | --- | --- |
| SEV1 | Site down, wrong charges, data leak, check-in down at show time | Within 15 minutes, all hands | Every 30 minutes to stakeholders |
| SEV2 | One core flow broken | Within 1 hour | Every 2 hours |
| SEV3 | Minor fault with workaround | Next working day | Daily |

Steps: detect → assign incident lead → contain (rollback or feature flag off) → fix → tell affected users → written review within 5 working days. Personal-data breaches are assessed for ICO reporting within 72 hours.

## 11.6 Maintenance and support SLA (proposed)

| Item | Target |
| --- | --- |
| Availability | 99.5% monthly (99.9% on release weekends) |
| Fan support replies | Within 24 hours; within 1 hour on show days |
| Partner support replies | Within 4 working hours |
| Security patches | Critical within 48 hours |
| Dependency updates | Monthly |
| Hypercare | 2 weeks after launch with daily triage |

All SLA values are TBD – Requires Stakeholder Confirmation once the support team is known.

## 11.7 Post-launch review and KPIs

A review two weeks after go-live covers what worked, incidents, KPIs against targets and the v1.1 and v2 backlog (forecast model, trailer tests, Day One Agent).

| KPI | Definition | Dashboard |
| --- | --- | --- |
| Pledge-to-ticket rate | Paid tickets ÷ pledged seats on booked shows | Admin campaigns |
| Shows booked | Show times that reached target | Admin, distributor demand |
| Fill rate | Checked-in fans ÷ seats | Cinema booked |
| Verified fans | Fans with verified numbers | Admin fans |
| Distributor revenue | Invoiced fees per month | Distributor billing, admin |
| Creator-driven tickets | Tickets with creator attribution | Creator payouts |
| Refund rate | Refunds ÷ charges | Admin |
| Uptime and error rate | From monitoring | Sentry, uptime |

## 11.8 Weekly status report template

| Field | Content |
| --- | --- |
| Week and sprint | e.g. Week of …, Sprint 2 day 6 |
| Overall status | Green / Amber / Red with one-line reason |
| Done this week | Stories accepted, milestones met |
| Planned next week | Stories and tasks |
| Blockers | What, who can unblock, by when |
| Risks | New or changed risks (IDs from the register) |
| Decisions needed | Question, options, owner |
| Metrics | Velocity, open bugs by priority, test pass rate |
| Budget | Spend vs plan (TBD) |

## 11.9 Handover

| Item | What is handed over | Format |
| --- | --- | --- |
| Source code | GitHub organisation owned by the FirstShow company; all repositories and admin rights | Repository transfer |
| Documentation | This package, user stories, design canvas, design system, OpenAPI spec, README per repo | Links in the main repo README |
| Environment setup | Local setup script and Docker Compose; steps to recreate staging and production | README and infrastructure notes |
| Third-party accounts | Payment provider, WhatsApp Business, email, Vercel, cloud, Cloudflare, Sentry, PostHog, domain registrar — all registered to a company email, never a personal one | Account owner list |
| Support | Runbooks for incidents, refunds, moving shows, adding films and cities | Runbooks |
| Known limitations | Forecast in “demand so far” stage; Day One Agent not built; translation coverage TBD | List in release notes |
| Roadmap | v1.1 and v2 backlog with priorities | Backlog board |

**Credentials handover procedure (no passwords are ever written in documents, chat or email):**

1. All secrets live in the secret manager and a company password manager (for example 1Password or Bitwarden business vault) owned by the company.
2. The receiving owner is invited to the vault and each service with their own account and two-step sign-in.
3. Ownership roles are transferred in each service; the outgoing person’s access is then removed.
4. All API keys and signing keys are rotated after handover, and the rotation is recorded in the audit log.
5. Recovery codes are stored in the vault only, and the handover is signed off on a checklist by both sides.
