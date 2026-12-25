# Seat stepper

Picks how many seats a fan pledges, from 1 to the maximum set in Prices and fees (6 by default).

- Two 44px round buttons around a number in the display face. The minus button dims at 1, the plus button dims at the maximum and explains the limit when pressed.
- Buttons carry `aria-label` ("Fewer seats", "More seats"); the number is in an `<output>` so changes are read out.
- The price summary under the stepper updates as the number changes.
