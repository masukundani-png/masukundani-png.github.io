const group = new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 });

/** R 120,000 (negative: −R 1,450) */
export function zar(v) {
  if (!Number.isFinite(v)) return '—';
  const n = Math.round(v);
  return `${n < 0 ? '−' : ''}R ${group.format(Math.abs(n))}`;
}
export const pct = (v, dp = 0) => (Number.isFinite(v) ? `${v.toFixed(dp)}%` : '—');
export const times = (v) => (Number.isFinite(v) ? `${v.toFixed(1)}×` : '—');
export const grouped = (v) => new Intl.NumberFormat('en-US', { maximumFractionDigits: 2 }).format(v);
