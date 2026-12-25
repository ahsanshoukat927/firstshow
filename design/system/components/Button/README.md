# Button

Buttons start an action: pledge, pay, send, book, save. Every label says what will happen.

| Variant | Class | Use |
|---|---|---|
| Primary | `fs-btn fs-btn--primary` | The one main action on a screen: "Save card and pledge", "Book now". 52px tall on phones. |
| Secondary | `fs-btn fs-btn--secondary` | Side actions next to a primary: "Add to calendar", "Directions". |
| Outline | `fs-btn fs-btn--outline` | Second choice of equal weight on phones: "Pre-save", "Call it". |
| Amber outline | `fs-btn fs-btn--amber-outline` | Copy and share actions: "Copy", "Can't go? Transfer ticket". |
| Danger | `fs-btn fs-btn--danger` | Destructive actions: "Cancel transfer", "Block", "Refund". Always confirm first. |
| Small | add `fs-btn--small` | Table rows and dense dashboards (40px). |

- One primary per screen. On phones, stack full-width buttons with 10px between them.
- Links that navigate use `<a class="fs-btn ...">`; actions on the page use `<button>`.
- The consumer provides the label and, for icon-only buttons, an `aria-label`.
