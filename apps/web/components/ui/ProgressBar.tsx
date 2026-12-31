import { cn } from "./cn";

type ProgressBarProps = {
  value: number;
  /** The target. */
  max: number;
  /** Read by screen readers. Always show the numbers in words next to the bar too. */
  label: string;
  /** 8px tall, for tables. */
  small?: boolean;
  /** A range drawn behind the fill, in the same units as `value`. */
  band?: { from: number; to: number };
};

export function ProgressBar({ value, max, label, small = false, band }: ProgressBarProps) {
  const percent = (n: number) => (max > 0 ? Math.min(100, Math.max(0, (n / max) * 100)) : 0);
  return (
    <div
      role="progressbar"
      aria-label={label}
      aria-valuemin={0}
      aria-valuemax={max}
      aria-valuenow={Math.min(max, Math.max(0, value))}
      className={cn("relative overflow-hidden rounded-pill bg-border", small ? "h-2" : "h-2.5")}
    >
      {band && (
        <span
          className="absolute inset-y-0 bg-amber-band"
          style={{
            insetInlineStart: `${percent(band.from)}%`,
            width: `${percent(band.to) - percent(band.from)}%`,
          }}
        />
      )}
      <span
        className="absolute inset-y-0 start-0 rounded-pill bg-amber"
        style={{ width: `${percent(value)}%` }}
      />
    </div>
  );
}
