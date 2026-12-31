import { cn } from "./cn";

type SwitchProps = {
  checked: boolean;
  onCheckedChange: (checked: boolean) => void;
  /** The setting's name, read by screen readers. */
  label: string;
  /** Stays focusable, so its label can still be read. Say why next to it. */
  disabled?: boolean;
};

/** Turns a setting on or off straight away. */
export function Switch({ checked, onCheckedChange, label, disabled = false }: SwitchProps) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      aria-label={label}
      aria-disabled={disabled || undefined}
      onClick={() => {
        if (!disabled) onCheckedChange(!checked);
      }}
      className={cn(
        "h-touch-min w-[52px] shrink-0 py-[7px]",
        disabled ? "cursor-not-allowed opacity-50" : "cursor-pointer",
      )}
    >
      <span
        className={cn(
          "relative block h-[30px] w-[52px] rounded-pill",
          checked ? "bg-amber" : "bg-border",
        )}
      >
        <span
          className={cn(
            "absolute top-[3px] size-6 rounded-pill bg-text",
            checked ? "start-[25px]" : "start-[3px]",
          )}
        />
      </span>
    </button>
  );
}
