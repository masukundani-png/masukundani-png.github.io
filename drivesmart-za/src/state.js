import { DEFAULTS, TERMS } from './finance.js';

const KEY = 'drivesmart-za:v1';

const validRows = (rows) => Array.isArray(rows)
  && rows.every((r) => r && typeof r.id === 'string' && typeof r.label === 'string' && Number.isFinite(r.amount));

/** Saved values are only used where they have the same shape as the defaults. */
export function restore(saved) {
  const state = { ...DEFAULTS };
  if (!saved || typeof saved !== 'object') return state;
  for (const [key, fallback] of Object.entries(DEFAULTS)) {
    const v = saved[key];
    if (key === 'needs') {
      if (validRows(v)) state.needs = fallback.map((d) => ({ ...d, amount: v.find((r) => r.id === d.id)?.amount ?? d.amount }));
    } else if (key === 'wants') {
      if (validRows(v)) state.wants = v;
    } else if (key === 'checklist') {
      if (v && typeof v === 'object') state.checklist = v;
    } else if (typeof v === typeof fallback && (typeof v !== 'number' || Number.isFinite(v))) {
      state[key] = v;
    }
  }
  if (!TERMS.includes(state.term)) state.term = DEFAULTS.term;
  return state;
}

// Storage can be unavailable (private mode, some file:// setups); the app works without it.
export function load() {
  try { return restore(JSON.parse(localStorage.getItem(KEY))); } catch { return { ...DEFAULTS }; }
}
export function save(state) {
  try { localStorage.setItem(KEY, JSON.stringify(state)); } catch { /* not persisted */ }
}
