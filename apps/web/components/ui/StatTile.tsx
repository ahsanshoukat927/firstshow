type StatTileProps = { label: string; value: string; note: string };

export function StatTile({ label, value, note }: StatTileProps) {
  return (
    <div className="rounded-xl border border-border bg-surface p-[18px]">
      <div className="text-small text-text-muted">{label}</div>
      <div className="mt-1.5 font-display text-stat">{value}</div>
      <div className="mt-1 text-small text-text-muted">{note}</div>
    </div>
  );
}
