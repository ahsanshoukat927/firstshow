# Input

Text fields for phone numbers, codes, emails, names and amounts.

- Always a visible `<label class="fs-label">` above the field, tied with `for`/`id`. Hints go below in `fs-hint`.
- Phone numbers use `type="tel"`, codes `inputmode="numeric" autocomplete="one-time-code"`, money `inputmode="decimal"`.
- Errors: set `aria-invalid="true"` (danger border) and write the fix under the field: "That code didn't match. Check WhatsApp for the newest one."
- Card fields are never ours: they are hosted by the payment provider inside a dashed frame labelled as such.
- 16px text so phones don't zoom on focus.
