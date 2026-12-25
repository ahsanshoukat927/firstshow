# FirstShow

FirstShow (firstshow.live) lets fans of Pakistani and Indian films living abroad pre-save upcoming films and pledge to bring a screening to their city. When enough fans pledge for a show time, the screening is booked with the distributor and a local cinema. This system is the single reference for building its fan site, the distributor, cinema and creator dashboards, the admin tools, emails and WhatsApp messages.

The source of truth for every value here is the FirstShow screens design canvas (72 screens). If a screen and this system disagree, this system wins and the screen gets fixed.

## Content fundamentals

**Voice.** Plain, warm and exact, like a friend who works at the cinema. Short sentences. Say what happens to the fan's money and when.

- Say "Your card is saved now and charged only if the screening is booked." Never "Pre-authorised" or "hold".
- Say "Target missed. Nothing was charged." Never soften money facts.
- Forecasts are ranges and chances: "2,050 to 2,750 tickets, 8 in 10 chance". Never "hit" or "flop", never a single guaranteed number.
- Low scores stay private to the distributor before release. Public pages show only what is safe to show.
- Buttons say what happens: "Save card and pledge", "Send ticket free", "Book now". Not "Submit" or "Continue" alone.
- Sentence case everywhere, including buttons and headings. No exclamation marks except a single one in a celebration (ticket accepted).
- Numbers: "93 of 150 fans pledged", "19 days left", "Fri 18 Dec, 7:30 pm". Use the city name, never "your area".
- Creators' posts that earn money are ads: the product always reminds them to label posts "Ad" or #ad.

**Placeholders.** In designs, anything not decided yet is written in square brackets in capitals: `[FILM TITLE ONE]`, `[SEAT PRICE]`, `[CINEMA NAME]`. In code these come from live data or the Prices and fees settings, never hard-coded. Sample numbers in designs are labelled "sample data".

**Languages.** English, Urdu, Hindi and Punjabi (Shahmukhi and Gurmukhi). Urdu and Shahmukhi run right to left. Film titles, prices and phone numbers stay in their original script inside translated text, wrapped in `dir="ltr"`.

## Visual foundations

**Colour.** A dark night ground (`night`) with one brand colour, `amber`, used for the things that move a fan forward: the primary button, pledge progress, the selected tab, links and the logo. Keep amber scarce: one primary amber button per screen. `amber-tint` marks selected or highlighted areas, with amber or `text` on top.

Status always comes as a pair: `success-bg` + `success-text` (booked, charged, credit added), `danger-bg` + `danger-text` (missed, blocked, private, destructive), `neutral-bg` + `neutral-text` (joined, waiting on nothing, informational), and `amber-tint` + `amber` for "in progress, needs attention". Never show status by colour alone: the pill always has words.

**Paper.** Tickets are the one light object: `paper` with `paper-ink`, a dashed `paper-rule` tear line and the QR code below it. The toast uses the same paper so confirmations feel like a receipt.

**Type.** `Space Grotesk` (display family) for headings, film titles and numbers; `Inter` (sans) for everything else. Urdu uses Noto Nastaliq Urdu for headings and Noto Naskh Arabic for body, one size larger than English and with tall line heights (1.7 body, 1.9 headings). Hindi uses Noto Sans Devanagari, Gurmukhi uses Noto Sans Gurmukhi. All fonts load from Google Fonts.

**Shape.** Fully round buttons, chips and switches (`radius-pill`). Cards at `radius-xl` (14px), tickets at `radius-2xl` (16px), inputs at `radius-md` (10px). Cards are flat: `surface` with a 1px `border`. The only shadow is `shadow-toast`.

**Spacing and layout.** Phones are designed at 390 x 844 with 20px side padding and 16px between sections. Desktop dashboards use a 1216px content column inside 32px padding, 24px between sections, and wrap columns with flexbox rather than fixed breakpoints. Every tap target is at least 44px (`touch-min`); the primary phone button is 52px (`button-lg`).

**Motion.** None, apart from the toast appearing for about 3 seconds. No animated counters, no parallax.

**Do not use:** gradients, emoji as icons, coloured left-border cards, drop shadows on cards, more than one amber button in a view.

## Iconography

Line icons drawn inline as SVG on a 24 x 24 grid, `stroke-width: 2`, round caps and joins, no fill, coloured with `stroke="currentColor"`. Typical: back chevron, search, bookmark (My films), ticket, bell (inbox with an amber count badge), check, play (filled). Mirror direction icons (back chevrons, arrows) in right-to-left layouts. Icons always sit next to words or carry an `aria-label`.

## Logo

An amber cinema ticket with a play symbol cut out of it, followed by the wordmark "First**Show**": "First" in `text`, "Show" in `amber`, both Space Grotesk 700. The mark files are in Assets > Logos. Keep clear space of half the mark's height on all sides, never below 20px tall, never recolour it outside amber on dark or `paper-ink` on paper, never stretch it or add effects.

## Accessibility

- Text contrast 4.5:1 or more on its background (all text tokens pass on their stated grounds). `text-disabled` is for control borders only.
- Switches use `role="switch"` and `aria-checked`; choice chips use `aria-pressed`; tabs use `role="tab"` and `aria-selected`.
- Confirmations are announced through one polite live region (the toast).
- Progress bars carry `role="progressbar"` with min, max and current values.
- Destructive actions ask to confirm in place and, for admins, record a reason.

## Components

Button, Chip, Input, Switch, Checkbox, Seat stepper, Status pill, Progress bar, Card, Stat tile, Notice, Toast, Ticket, Desktop header and Bottom nav. Each has guidelines and a live preview. Their class names come from `components/bundle.css` (prefix `fs-`), which reads the tokens as CSS variables.
