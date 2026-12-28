import React, { useId, useState } from 'react';
import { AlertTriangle, CheckCircle2, Info, XCircle } from 'lucide-react';
import { grouped } from './format.js';

export function Card({ title, subtitle, children, className = '', action }) {
  return (
    <section className={`min-w-0 rounded-2xl border border-line bg-surface p-4 shadow-sm sm:p-5 ${className}`}>
      {title && (
        <div className="mb-4 flex flex-wrap items-start justify-between gap-2">
          <div>
            <h2 className="text-base font-semibold">{title}</h2>
            {subtitle && <p className="mt-0.5 text-sm text-muted">{subtitle}</p>}
          </div>
          {action}
        </div>
      )}
      {children}
    </section>
  );
}

/** Numeric input that shows thousands separators at rest and lets the field be emptied while typing. */
export function NumberField({ label, value, onChange, prefix, suffix, hint, disabled, max = 1e9, compact, ariaLabel, plain }) {
  const id = useId();
  const [draft, setDraft] = useState(null);
  const rounded = Math.round(value * 100) / 100;
  const shown = draft ?? (plain ? String(rounded) : grouped(rounded));
  const handle = (e) => {
    const raw = e.target.value.replace(/[^\d.]/g, '');
    setDraft(raw);
    const n = parseFloat(raw);
    onChange(Number.isFinite(n) ? Math.min(n, max) : 0);
  };
  return (
    <div className="min-w-0">
      {label && <label htmlFor={id} className="mb-1 block text-sm font-medium">{label}</label>}
      <div className={`flex items-center rounded-lg border border-line bg-surface focus-within:border-accent ${disabled ? 'bg-soft text-muted' : ''}`}>
        {prefix && <span className="pl-3 text-sm text-muted">{prefix}</span>}
        <input
          id={id} type="text" inputMode="decimal" disabled={disabled} value={shown}
          aria-label={label ? undefined : ariaLabel}
          onFocus={(e) => e.target.select()}
          onMouseUp={(e) => { if (draft === null) e.preventDefault(); }}
          onBlur={() => setDraft(null)} onChange={handle}
          className={`w-full min-w-0 bg-transparent px-2 tabular-nums outline-none ${compact ? 'py-1.5 text-sm' : 'py-2'}`}
        />
        {suffix && <span className="pr-3 text-sm whitespace-nowrap text-muted">{suffix}</span>}
      </div>
      {hint && <p className="mt-1 text-xs text-muted">{hint}</p>}
    </div>
  );
}

export function Slider({ label, value, onChange, min = 0, max = 100, step = 1 }) {
  return (
    <input type="range" aria-label={label} min={min} max={max} step={step} value={value}
      onChange={(e) => onChange(Number(e.target.value))} className="w-full" />
  );
}

export function Segmented({ label, options, value, onChange }) {
  return (
    <div role="group" aria-label={label} className="flex flex-wrap gap-1.5">
      {options.map((o) => (
        <button key={o.value} type="button" aria-pressed={value === o.value} onClick={() => onChange(o.value)}
          className={`rounded-lg border px-3 py-1.5 text-sm font-medium ${value === o.value ? 'border-accent bg-accent text-accent-ink' : 'border-line hover:bg-soft'}`}>
          {o.label}
        </button>
      ))}
    </div>
  );
}

export function Toggle({ label, checked, onChange }) {
  return (
    <button type="button" role="switch" aria-checked={checked} onClick={() => onChange(!checked)}
      className="inline-flex items-center gap-2 text-left text-sm font-medium">
      <span className={`relative h-5 w-9 shrink-0 rounded-full transition-colors ${checked ? 'bg-accent' : 'bg-muted/50'}`}>
        <span className={`absolute top-0.5 h-4 w-4 rounded-full bg-white transition-all ${checked ? 'left-[18px]' : 'left-0.5'}`} />
      </span>
      {label}
    </button>
  );
}

const TONES = {
  good: { box: 'bg-good-soft', icon: CheckCircle2, color: 'text-good' },
  warn: { box: 'bg-warn-soft', icon: AlertTriangle, color: 'text-ink' },
  risk: { box: 'bg-risk-soft', icon: XCircle, color: 'text-risk' },
  info: { box: 'bg-soft', icon: Info, color: 'text-muted' },
};

export function Note({ tone = 'info', children }) {
  const t = TONES[tone];
  return (
    <div className={`flex gap-2.5 rounded-xl p-3 text-sm ${t.box}`}>
      <t.icon className={`mt-0.5 h-4 w-4 shrink-0 ${t.color}`} aria-hidden />
      <div>{children}</div>
    </div>
  );
}

export function Chip({ tone, children }) {
  const t = TONES[tone];
  return (
    <span className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-semibold whitespace-nowrap ${t.box}`}>
      <t.icon className={`h-3.5 w-3.5 ${t.color}`} aria-hidden />{children}
    </span>
  );
}

export function Row({ label, value, strong }) {
  return (
    <div className={`flex justify-between gap-3 py-1.5 text-sm ${strong ? 'border-t border-line font-semibold' : ''}`}>
      <dt className={strong ? '' : 'text-muted'}>{label}</dt>
      <dd className="text-right whitespace-nowrap tabular-nums">{value}</dd>
    </div>
  );
}

export const Swatch = ({ color }) => (
  <span aria-hidden className="inline-block h-2.5 w-2.5 shrink-0 rounded-sm" style={{ background: color }} />
);

export const tooltipStyle = {
  contentStyle: { background: 'var(--surface)', border: '1px solid var(--line)', borderRadius: 10, fontSize: 13 },
  itemStyle: { color: 'var(--ink)' },
  labelStyle: { color: 'var(--ink)', fontWeight: 600 },
};
