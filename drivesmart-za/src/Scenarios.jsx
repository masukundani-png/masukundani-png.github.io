import React, { useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { Card, Toggle, Note, Swatch, Chip, tooltipStyle } from './ui.jsx';
import { zar } from './format.js';
import { scenarios } from './finance.js';

const METRICS = [
  ['Cash needed up front', (x) => x.upfront],
  ['Instalment + admin fee', (x) => x.deal.monthly],
  ['Monthly cash outflow (car)', (x) => x.monthly, true],
  ['Total interest over loan', (x) => x.deal.totalInterest],
  ['Balloon owing at the end', (x) => x.deal.balloon],
  ['Total cost of car', (x) => x.deal.totalCost, true],
  ['Remaining monthly buffer', (x) => x.buffer, true],
];
const PARTS = [['principal', 'Principal and fees', 'var(--s1)'], ['interest', 'Interest', 'var(--s2)'], ['running', 'Running costs', 'var(--s3)']];

const status = (buffer, net) => (buffer < 0 ? ['risk', 'Negative'] : buffer < net * 0.1 ? ['warn', 'Thin'] : ['good', 'Positive']);

export default function Scenarios({ s }) {
  const [rateShock, setRate] = useState(false);
  const [fuelShock, setFuel] = useState(false);
  const base = scenarios(s);
  const stressed = scenarios(s, { rateShock, fuelShock });
  const shocked = rateShock || fuelShock;
  const you = stressed[0];
  const chart = base.map((x) => ({
    name: x.name.replace(' (60 mo)', ''),
    principal: x.deal.totalCost - x.deal.totalInterest,
    interest: x.deal.totalInterest,
    running: x.runningTotal,
    term: x.deal.term,
  }));

  return (
    <div className="space-y-4">
      <Card title="Side-by-side funding matrix" subtitle={`Same ${zar(base[0].deal.price)} car. “Your deal” uses your ${s.term}-month settings; the others run 60 months.`}>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[44rem] text-sm tabular-nums">
            <thead>
              <tr className="border-b border-line">
                <th className="sticky left-0 bg-surface py-2 text-left font-medium text-muted">Measure</th>
                {base.map((x, i) => <th key={x.id} className={`px-2 py-2 text-right font-semibold ${i === 0 ? 'bg-soft' : ''}`}>{x.name}</th>)}
              </tr>
            </thead>
            <tbody>
              {METRICS.map(([label, get, strong]) => (
                <tr key={label} className="border-b border-line">
                  <th scope="row" className="sticky left-0 bg-surface py-2 pr-2 text-left font-normal text-muted">{label}</th>
                  {base.map((x, i) => <td key={x.id} className={`px-2 py-2 text-right whitespace-nowrap ${strong ? 'font-semibold' : ''} ${i === 0 ? 'bg-soft' : ''}`}>{zar(get(x))}</td>)}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="mt-3 text-xs text-muted">The cash option assumes you already have the full price saved. It ignores the return that money could earn, and leaves you with less of an emergency fund. Running costs are the same in every column.</p>
      </Card>

      <Card title="Principal, interest and running costs" subtitle="Totals over each loan term (60 months for cash), at today's running costs">
        <ul className="mb-2 flex flex-wrap gap-4 text-sm">
          {PARTS.map(([k, label, c]) => <li key={k} className="flex items-center gap-1.5"><Swatch color={c} />{label}</li>)}
        </ul>
        <div className="h-72">
          <ResponsiveContainer>
            <BarChart data={chart} layout="vertical" margin={{ left: 0, right: 16 }}>
              <CartesianGrid horizontal={false} stroke="var(--line)" />
              <XAxis type="number" tickFormatter={(v) => `R${Math.round(v / 1000)}k`} tick={{ fill: 'var(--muted)', fontSize: 12 }} stroke="var(--line)" />
              <YAxis type="category" dataKey="name" width={96} tick={{ fill: 'var(--muted)', fontSize: 12 }} stroke="var(--line)" />
              <Tooltip {...tooltipStyle} formatter={(v) => zar(v)} cursor={{ fill: 'var(--soft)' }} />
              {PARTS.map(([k, label, c]) => <Bar key={k} dataKey={k} name={label} stackId="a" fill={c} stroke="var(--surface)" strokeWidth={2} barSize={22} isAnimationActive={false} />)}
            </BarChart>
          </ResponsiveContainer>
        </div>
        <details className="mt-2">
          <summary className="text-sm font-medium">Show as a table</summary>
          <div className="overflow-x-auto">
            <table className="mt-2 w-full text-sm tabular-nums">
              <thead><tr className="border-b border-line text-muted"><th className="text-left font-medium">Option</th>{PARTS.map(([k, label]) => <th key={k} className="pl-2 text-right font-medium">{label}</th>)}</tr></thead>
              <tbody>{chart.map((r) => <tr key={r.name} className="border-b border-line"><th scope="row" className="py-1 text-left font-normal">{r.name}</th>{PARTS.map(([k]) => <td key={k} className="pl-2 text-right">{zar(r[k])}</td>)}</tr>)}</tbody>
            </table>
          </div>
        </details>
      </Card>

      <Card title="Interest rate and fuel shock stress test">
        <div className="mb-4 flex flex-wrap gap-x-8 gap-y-3">
          <Toggle label="+2% interest rate hike" checked={rateShock} onChange={setRate} />
          <Toggle label="+20% fuel price increase" checked={fuelShock} onChange={setFuel} />
        </div>
        <div aria-live="polite">
          <Note tone={status(you.buffer, s.netPay)[0]}>
            {you.buffer >= 0
              ? <>Your cash flow <strong>stays positive</strong>{shocked ? ' under this shock' : ''}: {zar(you.buffer)} left each month{shocked && <> ({zar(you.buffer - base[0].buffer)})</>}.</>
              : <>Your cash flow <strong>turns negative</strong>: you are {zar(-you.buffer)} short each month{shocked && <> ({zar(you.buffer - base[0].buffer)})</>}.</>}
          </Note>
        </div>
        <div className="mt-3 overflow-x-auto">
          <table className="w-full text-sm tabular-nums">
            <thead><tr className="border-b border-line text-muted"><th className="py-1 text-left font-medium">Option</th><th className="pl-2 text-right font-medium">Buffer now</th><th className="pl-2 text-right font-medium">{shocked ? 'Under shock' : 'Stressed'}</th><th className="pl-2 text-right font-medium">Cash flow</th></tr></thead>
            <tbody>
              {stressed.map((x, i) => {
                const [tone, label] = status(x.buffer, s.netPay);
                return (
                  <tr key={x.id} className="border-b border-line last:border-0">
                    <th scope="row" className="py-2 text-left font-normal">{x.name}</th>
                    <td className="pl-2 text-right whitespace-nowrap">{zar(base[i].buffer)}</td>
                    <td className="pl-2 text-right font-semibold whitespace-nowrap">{zar(x.buffer)}</td>
                    <td className="pl-2 text-right"><Chip tone={tone}>{label}</Chip></td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        <p className="mt-3 text-xs text-muted">The rate shock applies to a variable (prime-linked) loan over its whole term; a fixed-rate contract would not change. “Thin” means less than 10% of take-home pay is left.</p>
      </Card>
    </div>
  );
}
