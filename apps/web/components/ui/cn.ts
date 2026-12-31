/** Joins class names, skipping empty ones. */
export function cn(...classes: (string | false | undefined)[]) {
  return classes.filter(Boolean).join(" ");
}
