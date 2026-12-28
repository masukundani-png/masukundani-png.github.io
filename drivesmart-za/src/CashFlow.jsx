import React from 'react';
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid } from 'recharts';
import { Plus, Trash2 } from 'lucide-react';
import { Card, NumberField, Slider, Note, Row, Swatch, tooltipStyle } from './ui.jsx';
import { zar, pct } from './format.js';
import { sum } from './finance.js';

export function categories(s, model) {
  const need = (id) => s.needs.find((r) => r.id === id)?.amount || 0;
  return [
    { name: 'Car finance', value: model.deal.monthly, color: 'var(--s1)' },
    { name: 'Car running costs', value: model.running, color: 'var(--s2)' },
    { name: 'Housing & utilities', value: need('rent') + need('utilities'), color: 'var(--s3)' },
    { name: 'Groceries & medical', value: need('groceries') + need('medical'), color: 'var(--s4)' },
    { name: 'Existing debt', value: need('debt'), color: 'var(--s5)' },
    { name: 'Lifestyle & e-hailing', value: model.bud.after.wants, color: 'var(--s6)' },
    { name: 'Left to save', value: Math.max(0, model.bud.after.savings), color: 'var(--rest)' },
  ];
}

const SPLIT = [['needs', 'Needs', 'var(--s1)'], ['wants', 'Wants', 'var(--s2)'], ['savings', 'Savings / investing', 'var(--s3)']];

function Donut({ s, model }) {
  const data = categories(s, model);
  const total = sum(data.map((d) => ({ amount: d.value })));
  const short = -model.bud.after.savings;
  return (
    <div className="grid items-center gap-4 sm:grid-cols-2">
      <div className="relative h-60">
        <ResponsiveContainer>
          <PieChart>
            <Pie data={data.filter((d) => d.value > 0)} dataKey="value" nameKey="name" innerRadius="62%" outerRadius="95%"
              stroke="var(--surface)" strokeWidth={2} isAnimationActive={false}>
              {data.filter((d) => d.value > 0).map((d) => <Cell key={d.name} fill={d.color} />)}
            </Pie>
            <Tooltip {...tooltipStyle} formatter={(v) => zar(v)} wrapperStyle={{ zIndex: 10 }} />
          </PieChart>
        </ResponsiveContainer>
        <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-xs text-muted">{short > 0 ? 'Short each month' : 'Monthly take-home'}</span>
          <span className="text-xl font-semibold">{zar(short > 0 ? short : s.netPay)}</span>
        </div>
      </div>
      <table className="w-full text-sm">
        <caption className="sr-only">Monthly expense breakdown after buying the car</caption>
        <tbody>
          {data.map((d) => (
            <tr key={d.name} className="border-b border-line last:border-0">
              <th scope="row" className="py-1.5 text-left font-normal"><span className="flex items-center gap-2"><Swatch color={d.color} />{d.name}</span></th>
              <td className="py-1.5 text-right whitespace-nowrap tabular-nums">{zar(d.value)}</td>
              <td className="w-12 py-1.5 text-right text-muted tabular-nums">{pct(total ? d.value / total * 100 : 0)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function Split({ bud }) {
  const share = (v) => (bud.net > 0 ? v / bud.net * 100 : 0);
  const rows = [['Before car', bud.before], ['After car', bud.after], ['50/30/20', { needs: bud.net * 0.5, wants: bud.net * 0.3, savings: bud.net * 0.2 }]];
  const data = rows.map(([name, r]) => ({ name, needs: share(r.needs), wants: share(r.wants), savings: share(Math.max(0, r.savings)) }));
  const max = Math.max(100, Math.ceil(Math.max(...data.map((d) => d.needs + d.wants + d.savings)) / 25) * 25);
  return (
    <>
      <ul className="mb-2 flex flex-wrap gap-4 text-sm">
        {SPLIT.map(([k, label, c]) => <li key={k} className="flex items-center gap-1.5"><Swatch color={c} />{label}</li>)}
      </ul>
      <div className="h-48">
        <ResponsiveContainer>
          <BarChart data={data} layout="vertical" margin={{ left: 0, right: 12 }}>
            <CartesianGrid horizontal={false} stroke="var(--line)" />
            <XAxis type="number" domain={[0, max]} tickFormatter={(v) => `${v}%`} tick={{ fill: 'var(--muted)', fontSize: 12 }} stroke="var(--line)" />
            <YAxis type="category" dataKey="name" width={82} tick={{ fill: 'var(--muted)', fontSize: 12 }} stroke="var(--line)" />
            <Tooltip {...tooltipStyle} formatter={(v) => pct(v, 1)} cursor={{ fill: 'var(--soft)' }} />
            {SPLIT.map(([k, label, c]) => <Bar key={k} dataKey={k} name={label} stackId="a" fill={c} stroke="var(--surface)" strokeWidth={2} barSize={22} isAnimationActive={false} />)}
          </BarChart>
        </ResponsiveContainer>
      </div>
      <div className="overflow-x-auto">
        <table className="mt-3 w-full text-sm tabular-nums">
          <thead><tr className="border-b border-line text-muted"><th className="py-1 text-left font-medium">Monthly</th>{rows.map(([n]) => <th key={n} className="py-1 pl-2 text-right font-medium">{n}</th>)}</tr></thead>
          <tbody>
            {SPLIT.map(([k, label]) => (
              <tr key={k} className="border-b border-line last:border-0">
                <th scope="row" className="py-1.5 text-left font-normal">{label}</th>
                {rows.map(([n, r]) => <td key={n} className="py-1.5 pl-2 text-right whitespace-nowrap">{zar(r[k])}</td>)}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}

function TradeOffs({ s, model }) {
  const { bud, carMonthly } = model;
  const { after, before, trim, target } = bud;
  const notes = [];
  if (after.savings < 0) notes.push(['risk', <>This car puts you <strong>{zar(-after.savings)}/mo in deficit</strong>. It is not affordable on these numbers.</>]);
  if (trim > 0.5) {
    notes.push(['warn', trim <= bud.trimmable
      ? <>To maintain your 20% savings rate ({zar(target)}), you need to trim <strong>{zar(trim)}/mo</strong> from discretionary lifestyle spending.</>
      : <>To maintain your 20% savings rate you need to find <strong>{zar(trim)}/mo</strong>, more than your whole {zar(bud.trimmable)} discretionary budget. Cutting wants alone will not do it: choose a cheaper car, a bigger deposit or lower fixed costs.</>]);
    const biggest = [...s.wants].sort((a, b) => b.amount - a.amount)[0];
    if (biggest?.amount > 0 && trim <= bud.trimmable) notes.push(['info', <>Your largest want is <strong>{biggest.label}</strong> at {zar(biggest.amount)}/mo.</>]);
  } else notes.push(['good', <>You keep a 20% savings rate after buying the car, with {zar(after.savings - target)}/mo to spare.</>]);
  if (bud.net > 0 && after.needs > bud.net * 0.5) notes.push(['warn', <>Needs would take {pct(after.needs / bud.net * 100)} of take-home pay, above the 50% guideline by {zar(after.needs - bud.net * 0.5)}.</>]);
  if (bud.uberSaving > 0) notes.push(['info', <>Replacing e-hailing saves {zar(bud.uberSaving)}/mo, so the real extra cost of the car is <strong>{zar(carMonthly - bud.uberSaving)}/mo</strong>.</>]);
  notes.push(['info', <>Monthly savings go from {zar(before.savings)} to {zar(after.savings)}. You also need {zar(model.deal.deposit)} up front.</>]);
  return <div className="space-y-2">{notes.map(([tone, body], i) => <Note key={i} tone={tone}>{body}</Note>)}</div>;
}

export default function CashFlow({ s, set, model }) {
  const { bud } = model;
  const edit = (key, id, patch) => set({ [key]: s[key].map((r) => (r.id === id ? { ...r, ...patch } : r)) });
  const addWant = () => set({ wants: [...s.wants, { id: `w${Date.now()}`, label: 'New category', amount: 0 }] });
  return (
    <div className="grid items-start gap-4 lg:grid-cols-2">
      <div className="space-y-4">
        <Card title="Fixed obligations (needs)" subtitle="Monthly amounts">
          <div className="grid gap-3 sm:grid-cols-2">
            {s.needs.map((r) => <NumberField key={r.id} label={r.label} prefix="R" value={r.amount} onChange={(v) => edit('needs', r.id, { amount: v })} />)}
          </div>
          <dl className="mt-3"><Row label="Total needs (excluding the car)" value={zar(sum(s.needs))} strong /></dl>
        </Card>

        <Card title="Lifestyle and discretionary (wants)" subtitle="Rename, add or remove categories">
          <div className="space-y-2">
            {s.wants.map((r) => (
              <div key={r.id} className="grid grid-cols-[1fr_auto] items-center gap-2 sm:grid-cols-[1fr_8rem_auto]">
                <input aria-label="Category name" value={r.label} maxLength={60} onChange={(e) => edit('wants', r.id, { label: e.target.value })}
                  className="col-span-2 min-w-0 rounded-lg border border-line bg-surface px-3 py-1.5 text-sm sm:col-span-1" />
                <NumberField ariaLabel={`${r.label} amount`} prefix="R" value={r.amount} compact onChange={(v) => edit('wants', r.id, { amount: v })} />
                <button type="button" aria-label={`Remove ${r.label}`} onClick={() => set({ wants: s.wants.filter((w) => w.id !== r.id) })}
                  className="rounded-lg p-2 text-muted hover:bg-soft"><Trash2 className="h-4 w-4" /></button>
              </div>
            ))}
          </div>
          <button type="button" onClick={addWant} className="mt-3 inline-flex items-center gap-1.5 rounded-lg border border-line px-3 py-1.5 text-sm font-medium hover:bg-soft"><Plus className="h-4 w-4" />Add category</button>
          <dl className="mt-3"><Row label="Total wants (excluding e-hailing)" value={zar(sum(s.wants))} strong /></dl>
        </Card>

        <Card title="Smart offset: e-hailing replacement" subtitle="Keep some rides for late nights out">
          <div className="space-y-3">
            <NumberField label="Current monthly Uber / Bolt spend" prefix="R" value={s.uberSpend} onChange={(v) => set({ uberSpend: v })} />
            <div>
              <p className="mb-1 flex justify-between text-sm font-medium"><span>Replaced by the car</span><span>{pct(s.uberReplacedPct)}</span></p>
              <Slider label="Percentage of e-hailing replaced by the car" value={s.uberReplacedPct} step={5} onChange={(v) => set({ uberReplacedPct: v })} />
            </div>
            <dl>
              <Row label="E-hailing you still pay" value={zar(bud.uberAfter)} />
              <Row label="Real monthly saving" value={zar(bud.uberSaving)} strong />
            </dl>
          </div>
        </Card>
      </div>

      <div className="space-y-4">
        <Card title="Where the money goes" subtitle="Monthly expense breakdown after buying the car"><Donut s={s} model={model} /></Card>
        <Card title="50/30/20 budget" subtitle="Share of take-home pay, before and after the car"><Split bud={bud} /></Card>
        <Card title="Trade-offs"><TradeOffs s={s} model={model} /></Card>
      </div>
    </div>
  );
}
