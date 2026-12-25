# Progress bar

Shows pledges toward a show time's target, and on the forecast the predicted range behind it.

- Track `border`, fill `amber`, 10px tall on fan screens (8px in tables). Optional `fs-progress__band` in `amber-band` shows the forecast range.
- `role="progressbar"` with `aria-valuemin`, `aria-valuemax` (the target) and `aria-valuenow`.
- Always pair with words: "93 of 150 fans pledged · 57 to go". In right-to-left layouts the fill starts from the right.
