import React from 'react';
import { Card, NumberField, Slider, Segmented, Toggle, Note, Row, Chip } from './ui.jsx';
import { zar, pct, times } from './format.js';
import { TERMS, MAX_BALLOON, BANK_MIN_FINANCE, PRIME, fuelEstimate, loan, dealInputs } from './finance.js';

const RATES = [
  { label: `Prime (${PRIME}%)`, value: PRIME },
  { label: 'Used car avg (13.25%)', value: 13.25 },
  { label: 'Personal loan (18%)', value: 18 },
];

function Gauge({ ratio, verdict, price, net }) {
  const MAX = 9;
  const at = Math.min(ratio, MAX) / MAX * 100;
  const zones = [['good', 0, 4, 'Healthy ≤ 4×'], ['warn', 4, 6, 'Stretch 4–6×'], ['risk', 6, MAX, 'High risk > 6×']];
  return (
    <div>
      <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
        <p className="text-sm"><span className="text-2xl font-semibold">{times(ratio)}</span> <span className="text-muted">monthly take-home</span></p>
        <Chip tone={verdict.key}>{verdict.label}</Chip>
      </div>
      <div className="relative pt-1" role="img" aria-label={`Car price ${zar(price)} is ${times(ratio)} take-home pay: ${verdict.label}. The 4 times benchmark is ${zar(net * 4)}.`}>
        <div className="flex h-3 gap-0.5 overflow-hidden rounded-full">
          {zones.map(([tone, a, b]) => <div key={tone} style={{ width: `${(b - a) / MAX * 100}%`, background: `var(--${tone})` }} />)}
        </div>
        {Number.isFinite(ratio) && <div className="absolute top-0 h-5 w-1 -translate-x-1/2 rounded bg-ink ring-2 ring-surface" style={{ left: `${at}%` }} />}
      </div>
      <div className="mt-2 flex text-xs text-muted">
        {zones.map(([tone, a, b, label]) => <span key={tone} style={{ width: `${(b - a) / MAX * 100}%` }}>{label}</span>)}
      </div>
    </div>
  );
}

export default function Configurator({ s, set, model }) {
  const { price, deal, verdict, running, carMonthly } = model;
  const depositRand = price * s.depositPct / 100;
  const age = new Date().getFullYear() - s.carYear;
  const oldCar = !s.motorPlan || age >= 6;
  const estimate = fuelEstimate(s.kmMonth, s.kmPerLitre, s.petrolPrice);
  const refinance = deal.balloon > 0 ? loan(dealInputs(s, { price: deal.balloon, depositPct: 0, balloonPct: 0, term: 36, initiation: s.initiation })) : null;

  return (
    <div className="grid items-start gap-4 lg:grid-cols-2">
      <div className="space-y-4">
        <Card title="Income and 4-month rule">
          <div className="space-y-4">
            <NumberField label="Monthly net take-home pay" prefix="R" value={s.netPay} onChange={(v) => set({ netPay: v })} />
            <p className="text-sm">4-month take-home target price: <strong>{zar(s.netPay * 4)}</strong></p>
            <Gauge ratio={verdict.ratio} verdict={verdict} price={price} net={s.netPay} />
          </div>
        </Card>

        <Card title="Deal structure">
          <div className="space-y-5">
            <div className="space-y-2">
              <NumberField label="Vehicle purchase price" prefix="R" value={price} disabled={s.lockPrice} onChange={(v) => set({ price: v })} />
              <Toggle label="Lock to 4-month rule" checked={s.lockPrice} onChange={(v) => set({ lockPrice: v, price })} />
            </div>

            <div className="space-y-2">
              <div className="grid grid-cols-[2fr_1fr] gap-2">
                <NumberField label="Deposit (rand)" prefix="R" value={depositRand}
                  onChange={(v) => set({ depositPct: price > 0 ? Math.min(100, v / price * 100) : 0 })} />
                <NumberField label="Deposit %" suffix="%" value={s.depositPct} max={100} onChange={(v) => set({ depositPct: v })} />
              </div>
              <Slider label="Deposit percentage" value={s.depositPct} onChange={(v) => set({ depositPct: v })} />
            </div>

            <div className="space-y-2">
              <NumberField label="Balloon / residual payment" suffix={`% = ${zar(deal.balloon)}`} value={s.balloonPct} max={MAX_BALLOON} onChange={(v) => set({ balloonPct: v })} />
              <Slider label="Balloon percentage" value={s.balloonPct} max={MAX_BALLOON} onChange={(v) => set({ balloonPct: v })} />
              {deal.balloon > 0 ? (
                <Note tone="warn">
                  <strong>Lump-sum risk:</strong> you will still owe <strong>{zar(deal.balloon)}</strong> after month {s.term}.
                  If you cannot pay it or sell the car for at least that much, you must refinance it: about {zar(refinance.monthly)}/month for another 36 months at {pct(s.rate, 2)}.
                </Note>
              ) : <p className="text-xs text-muted">A balloon lowers the instalment but leaves a lump sum (up to {MAX_BALLOON}%) owing at the end, on which you pay interest all along.</p>}
            </div>

            <div className="space-y-2">
              <NumberField label="Interest rate (per year)" suffix="% p.a." value={s.rate} max={40} onChange={(v) => set({ rate: v })} />
              <Segmented label="Rate presets" options={RATES} value={s.rate} onChange={(v) => set({ rate: v })} />
            </div>

            <div>
              <p className="mb-1 text-sm font-medium">Loan term (months)</p>
              <Segmented label="Loan term in months" options={TERMS.map((t) => ({ label: String(t), value: t }))} value={s.term} onChange={(v) => set({ term: v })} />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <NumberField label="Initiation fee" prefix="R" value={s.initiation} hint="Added to the loan" onChange={(v) => set({ initiation: v })} />
              <NumberField label="Monthly admin fee" prefix="R" value={s.adminFee} hint="NCA service fee" onChange={(v) => set({ adminFee: v })} />
            </div>
          </div>
        </Card>
      </div>

      <div className="space-y-4">
        <Card title="Your deal">
          {deal.isCash ? (
            <Note tone="good">Cash purchase: pay <strong>{zar(deal.price)}</strong> up front, with no interest or credit fees.</Note>
          ) : (
            <>
              <p className="text-sm text-muted">Monthly finance payment</p>
              <p className="mb-2 text-4xl font-semibold">{zar(deal.monthly)}</p>
              <dl>
                <Row label="Deposit paid up front" value={zar(deal.deposit)} />
                <Row label="Amount financed (incl. initiation)" value={zar(deal.financed)} />
                <Row label="Instalment + admin fee" value={`${zar(deal.instalment)} + ${zar(deal.adminFee)}`} />
                <Row label={`Total interest over ${s.term} months`} value={zar(deal.totalInterest)} />
                <Row label="Balloon due at the end" value={zar(deal.balloon)} />
                <Row label="Total cost of car (price + interest + fees)" value={zar(deal.totalCost)} strong />
              </dl>
              {deal.financed < BANK_MIN_FINANCE && (
                <div className="mt-3"><Note tone="warn">You are financing under {zar(BANK_MIN_FINANCE)}. Many banks will not write a vehicle loan this small; you may be offered a personal loan at a higher rate instead.</Note></div>
              )}
            </>
          )}
        </Card>

        <Card title="True monthly running costs" subtitle="Total cost of ownership, on top of the instalment">
          <div className="space-y-4">
            <NumberField label="Comprehensive insurance" prefix="R" suffix="/mo" value={s.insurance} onChange={(v) => set({ insurance: v })}
              hint={deal.isCash ? 'Not compulsory for a cash car, but strongly advised' : 'Required by the lender while the car is financed'} />
            {!deal.isCash && !(s.insurance > 0) && <Note tone="risk">A financed car must carry comprehensive insurance. Enter a quote.</Note>}

            <div className="space-y-2">
              <NumberField label="Monthly fuel estimate" prefix="R" suffix="/mo" value={s.fuel} onChange={(v) => set({ fuel: v })} />
              <details className="rounded-xl border border-line p-3">
                <summary className="text-sm font-medium">Fuel helper: km ÷ km/L × price</summary>
                <div className="mt-3 grid grid-cols-3 gap-2">
                  <NumberField label="km / month" value={s.kmMonth} onChange={(v) => set({ kmMonth: v })} compact />
                  <NumberField label="km / L" value={s.kmPerLitre} onChange={(v) => set({ kmPerLitre: v })} compact />
                  <NumberField label="R / litre" value={s.petrolPrice} onChange={(v) => set({ petrolPrice: v })} compact />
                </div>
                <button type="button" onClick={() => set({ fuel: estimate })} className="mt-3 rounded-lg bg-accent px-3 py-1.5 text-sm font-semibold text-accent-ink">
                  Use {zar(estimate)} per month
                </button>
                <p className="mt-2 text-xs text-muted">The default R 26.72 is inland 95 unleaded for December 2026. Fuel prices change monthly, so check the current one.</p>
              </details>
            </div>

            <NumberField label="Maintenance and tyre buffer" prefix="R" suffix="/mo" value={s.maintenance} onChange={(v) => set({ maintenance: v })} />
            <div className="grid grid-cols-2 items-end gap-3">
              <NumberField label="Car model year" plain value={s.carYear} max={2100} onChange={(v) => set({ carYear: Math.round(v) })} />
              <div className="pb-2.5"><Toggle label="Still on a motor plan" checked={s.motorPlan} onChange={(v) => set({ motorPlan: v })} /></div>
            </div>
            {oldCar && (
              <Note tone={s.maintenance < 1500 ? 'warn' : 'info'}>
                {!s.motorPlan ? 'Out of motor plan' : `A ${age}-year-old car`}: one clutch, timing belt or set of tyres can cost several thousand rand.
                {s.maintenance < 1500 ? ' Consider a buffer of at least R 1,500 a month.' : ' Your buffer looks reasonable.'}
              </Note>
            )}
            <NumberField label="Licensing and tracker fee" prefix="R" suffix="/mo" value={s.licensing} onChange={(v) => set({ licensing: v })} />
          </div>
          <dl className="mt-4">
            <Row label="Running costs" value={`${zar(running)}/mo`} strong />
            <Row label="Finance plus running costs" value={`${zar(carMonthly)}/mo`} strong />
          </dl>
        </Card>
      </div>
    </div>
  );
}
