# Toast

A brief confirmation after an action that stays on the same screen: copied, sent, saved, exported.

- Paper background, ink text, a check icon and `shadow-toast`. Bottom centre, about 3 seconds, no buttons.
- Lives in one `role="status" aria-live="polite"` region per page.
- Write the result, not the action: "Invite link copied", "Ticket sent on WhatsApp", "Refund started. The fan has been messaged".
- Never use a toast for errors that need fixing; use a Notice or field error instead.
