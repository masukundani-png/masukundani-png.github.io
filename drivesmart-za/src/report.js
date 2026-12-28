import { zar, pct, times } from './format.js';
import { BANK_MIN_FINANCE } from './finance.js';

export const CHECKS = [
  { id: 'inspection', title: 'Dekra / AA multi-point inspection', detail: 'Book an independent inspection before paying any money. Ask about accident damage, chassis repairs and fluid leaks.' },
  { id: 'natis', title: 'NaTIS / eNaTIS registration and police clearance', detail: 'Match the VIN and engine number to the NaTIS registration certificate, confirm the seller may sell it, and get SAPS clearance that it is not stolen.' },
  { id: 'history', title: 'Service history verification', detail: 'Phone the dealer or workshop to confirm the stamped services and mileage. Check what is left of any motor or service plan.' },
  { id: 'insurance', title: 'Insurance quote before signing', detail: 'Get a comprehensive quote for this exact car and driver. Ask about excess, tracker requirements and balloon or credit shortfall cover.' },
  { id: 'threshold', title: 'Minimum bank finance threshold (R 75,000+)', detail: 'Confirm the amount you are financing meets the lender’s minimum, along with its limits on car age and mileage.' },
];

export const thresholdText = (deal) => (deal.isCash
  ? 'Cash purchase: no bank minimum applies.'
  : deal.financed >= BANK_MIN_FINANCE
    ? `You are financing ${zar(deal.financed)}, above the ${zar(BANK_MIN_FINANCE)} mark.`
    : `You are financing ${zar(deal.financed)}, below the ${zar(BANK_MIN_FINANCE)} mark.`);

// Same test as the on-screen note: can the gap be closed from wants alone?
function savingsGap(bud) {
  if (bud.trim <= 0.5) return [['Trim needed to save 20%', 'None']];
  if (bud.trim <= bud.trimmable) return [['Trim needed to save 20%', `${zar(bud.trim)} from wants`]];
  return [
    ['Monthly amount to find to save 20%', zar(bud.trim)],
    ['Warning', `This is more than your whole ${zar(bud.trimmable)} wants budget. Cutting wants alone will not do it: choose a cheaper car, a bigger deposit or lower fixed costs.`],
  ];
}

// Every section is [title, header row, ...rows]; both formats are built from this.
function sections(s, model, rows) {
  const { deal, verdict, health, bud, running, carMonthly, price } = model;
  return [
    ['Affordability verdict', ['Measure', 'Value'],
      ['Health score', `${health.score}/100 (${health.label})`],
      ['Price verdict (price against pay only)', `${verdict.label} (${times(verdict.ratio)} take-home pay)`],
      ['Monthly net take-home pay', zar(s.netPay)],
      ['4-month target price', zar(s.netPay * 4)],
      ['Savings rate after car', pct(health.savingsRate * 100, 1)],
      ...savingsGap(bud)],
    ['Deal', ['Item', 'Value'],
      ['Vehicle price', zar(price)],
      ['Deposit', `${zar(deal.deposit)} (${pct(s.depositPct, 1)})`],
      ['Balloon', zar(deal.balloon)],
      ['Interest rate and term', deal.isCash ? 'Cash purchase' : `${pct(s.rate, 2)} over ${s.term} months`],
      ['Monthly finance payment (incl. admin fee)', zar(deal.monthly)],
      ['Total interest', zar(deal.totalInterest)],
      ['Initiation fee (added to the loan)', zar(deal.initiation)],
      ['Admin fees over the term', deal.isCash ? zar(0) : `${zar(deal.totalAdmin)} (${zar(deal.adminFee)} a month)`],
      ['Total cost of car', zar(deal.totalCost)],
      ['Insurance per month', zar(s.insurance)],
      ['Fuel per month', zar(s.fuel)],
      ['Maintenance per month', zar(s.maintenance)],
      ['Licensing per month', zar(s.licensing)],
      ['Monthly running costs', zar(running)],
      ['Total monthly car cost', zar(carMonthly)]],
    ['Monthly budget', ['Category', 'Amount'], ...rows.map((r) => [r.name, zar(r.value)]),
      ...(bud.after.savings < 0 ? [['Shortfall', zar(-bud.after.savings)]] : [])],
    ['Lifestyle detail', ['Category', 'Amount'], ...s.wants.map((w) => [w.label, zar(w.amount)]),
      ['E-hailing after car', zar(bud.uberAfter)]],
    ['50/30/20', ['Group', 'Before car', 'After car', 'Guideline'],
      ...[['Needs', 'needs', 0.5], ['Wants', 'wants', 0.3], ['Savings', 'savings', 0.2]]
        .map(([n, k, share]) => [n, zar(bud.before[k]), zar(bud.after[k]), zar(bud.net * share)])],
    ['Pre-purchase checklist', ['Check', 'Done'], ...CHECKS.map((c) => [c.title, s.checklist[c.id] ? 'Yes' : 'No'])],
  ];
}

const mdCell = (v) => String(v).replace(/\\/g, '\\\\').replace(/\|/g, '\\|').replace(/[\r\n]+/g, ' ');
// Text starting with = + - @ would run as a formula in a spreadsheet, so it is prefixed.
const csvCell = (v) => {
  let t = String(v);
  if (/^[=+\-@\t\r]/.test(t)) t = `'${t}`;
  return /[",\r\n]/.test(t) ? `"${t.replace(/"/g, '""')}"` : t;
};

export function toMarkdown(s, model, rows, date) {
  const out = [`# DriveSmart ZA: car affordability report`, ``, `Generated ${date}. A planning estimate, not financial advice.`];
  for (const [title, head, ...body] of sections(s, model, rows)) {
    out.push('', `## ${title}`, '', `| ${head.join(' | ')} |`, `|${head.map(() => ' --- ').join('|')}|`);
    for (const row of body) out.push(`| ${row.map(mdCell).join(' | ')} |`);
  }
  return out.join('\n');
}

export function toCsv(s, model, rows, date) {
  const out = [['DriveSmart ZA report', date]];
  for (const [title, head, ...body] of sections(s, model, rows)) out.push([], [title], head, ...body);
  return out.map((r) => r.map(csvCell).join(',')).join('\r\n');
}
