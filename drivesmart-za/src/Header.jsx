import React, { useState } from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';
import { Chip } from './ui.jsx';
import { zar, pct, times } from './format.js';

export default function Header({ model }) {
  const { health, verdict, carMonthly, bud } = model;
  const [open, setOpen] = useState(false);
  const color = `var(--${health.key})`;
  const C = 2 * Math.PI * 22;
  const stats = [
    { label: 'Price vs pay', value: times(verdict.ratio), sub: verdict.label, tone: verdict.key },
    { label: 'Car per month', value: zar(carMonthly), sub: `${pct(health.carShare * 100)} of pay`, tone: health.carShare <= 0.2 ? 'good' : health.carShare <= 0.3 ? 'warn' : 'risk' },
    { label: 'Left over', value: zar(bud.after.savings), sub: `${pct(health.savingsRate * 100)} savings rate`, tone: health.savingsRate >= 0.1999 ? 'good' : bud.after.savings >= 0 ? 'warn' : 'risk' },
  ];
  return (
    <section aria-label="Your result" className="sticky top-0 z-20 border-b border-line bg-page/95 backdrop-blur">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-2 px-5 py-3">
        <button type="button" onClick={() => setOpen(!open)} aria-expanded={open} className="flex items-center gap-3 text-left">
          <svg width="56" height="56" viewBox="0 0 56 56" role="img" aria-label={`Score ${health.score} out of 100`}>
            <circle cx="28" cy="28" r="22" fill="none" stroke="var(--soft)" strokeWidth="6" />
            <circle cx="28" cy="28" r="22" fill="none" stroke={color} strokeWidth="6" strokeLinecap="round"
              strokeDasharray={`${(health.score / 100) * C} ${C}`} transform="rotate(-90 28 28)" />
            <text x="28" y="33" textAnchor="middle" fontSize="16" fontWeight="700" fill="var(--ink)">{health.score}</text>
          </svg>
          <span>
            <span className="block text-xs font-medium text-muted">Live Financial Health Score</span>
            <span className="flex items-center gap-1.5">
              <Chip tone={health.key}>{health.label}</Chip>
              {open ? <ChevronUp className="h-4 w-4 text-muted" /> : <ChevronDown className="h-4 w-4 text-muted" />}
            </span>
          </span>
        </button>
        <dl className="grid basis-full grid-cols-3 gap-2 sm:flex-1 sm:basis-0 sm:gap-6">
          {stats.map((s) => (
            <div key={s.label} className="min-w-0">
              <dt className="text-xs text-muted">{s.label}</dt>
              <dd className="font-serif text-lg text-heading sm:text-2xl">{s.value}</dd>
              <dd className="flex items-center gap-1 text-xs text-muted">
                <span aria-hidden className="h-2 w-2 shrink-0 rounded-full" style={{ background: `var(--${s.tone})` }} />{s.sub}
              </dd>
            </div>
          ))}
        </dl>
      </div>
      {open && (
        <div className="mx-auto max-w-6xl border-t border-line px-5 py-3">
          <ul className="grid gap-x-8 gap-y-2 sm:grid-cols-2">
            {health.parts.map((p) => (
              <li key={p.label} className="text-sm">
                <div className="flex justify-between gap-2"><span>{p.label}</span><span className="tabular-nums text-muted">{p.points}/{p.max}</span></div>
                <div className="mt-1 h-1.5 rounded-full bg-soft"><div className="h-full rounded-full bg-accent" style={{ width: `${(p.points / p.max) * 100}%` }} /></div>
              </li>
            ))}
          </ul>
          {health.caps.map((c) => <p key={c} className="mt-2 text-sm font-medium">{c}</p>)}
          <p className="mt-2 text-xs text-muted">Full marks: price up to 4× take-home pay, total car costs up to 20% of pay, at least 20% still saved, and no balloon, term over 60 months or deposit under 10%. This is a rule of thumb, not a credit score.</p>
        </div>
      )}
    </section>
  );
}
