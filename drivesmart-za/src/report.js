import { jsPDF } from 'jspdf';
import autoTable from 'jspdf-autotable';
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
      ['Deposit', zar(deal.deposit)],
      ['Deposit share of price', pct(s.depositPct, 1)],
      ['Balloon', zar(deal.balloon)],
      ['Interest rate and term', deal.isCash ? 'Cash purchase' : `${pct(s.rate, 2)} over ${s.term} months`],
      ['Monthly finance payment (incl. admin fee)', zar(deal.monthly)],
      ['Total interest', zar(deal.totalInterest)],
      ['Initiation fee (added to the loan)', zar(deal.initiation)],
      ['Admin fee per month', zar(deal.adminFee)],
      ['Admin fees over the term', zar(deal.totalAdmin)],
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

const TITLE = 'DriveSmart ZA: car affordability report';
const NOTE = 'A planning estimate, not financial advice. Amounts are in rand.';

// A cell that is only an amount becomes a plain number, so a spreadsheet can add it up.
const csvValue = (v) => {
  const m = /^(\u2212?)R ([\d,]+)$/.exec(v);
  return m ? `${m[1] ? '-' : ''}${m[2].replace(/,/g, '')}` : v;
};
// Text starting with = + - @ would run as a formula in a spreadsheet, so it is prefixed.
const csvCell = (v) => {
  let t = String(v);
  if (/^[=+\-@\t\r]/.test(t) && !/^-\d+$/.test(t)) t = `'${t}`;
  return /[",\r\n]/.test(t) ? `"${t.replace(/"/g, '""')}"` : t;
};

export function toCsv(s, model, rows, date) {
  const out = [[TITLE], ['Generated', date], [NOTE]];
  for (const [title, head, ...body] of sections(s, model, rows)) {
    out.push([], [title], head, ...body.map((r) => r.map(csvValue)));
  }
  return out.map((r) => r.map(csvCell).join(',')).join('\r\n');
}

// The built-in PDF fonts only cover Western European characters.
const pdfText = (v) => String(v).replace(/\u2212/g, '-').replace(/[^\x20-\x7e\xa0-\xff\u2013\u2014\u2018\u2019\u201c\u201d]/gu, '?');

export function toPdf(s, model, rows, date) {
  const doc = new jsPDF({ unit: 'mm', format: 'a4' });
  const margin = 14;
  doc.setFont('helvetica', 'bold').setFontSize(16).text(TITLE, margin, 18);
  doc.setFont('helvetica', 'normal').setFontSize(9).setTextColor(90);
  doc.text(pdfText(`Generated ${date}. ${NOTE}`), margin, 24);
  let y = 32;
  for (const [title, head, ...body] of sections(s, model, rows)) {
    // Start a new page rather than strand a heading or split a short table.
    if (y + 14 + body.length * 7 > doc.internal.pageSize.getHeight() - margin) { doc.addPage(); y = 18; }
    doc.setFont('helvetica', 'bold').setFontSize(11).setTextColor(20).text(title, margin, y);
    autoTable(doc, {
      startY: y + 2,
      margin: { left: margin, right: margin },
      head: [head],
      body: body.map((r) => r.map(pdfText)),
      theme: 'striped',
      styles: { fontSize: 9, cellPadding: 1.6 },
      headStyles: { fillColor: [30, 95, 191] },
      columnStyles: { 0: { cellWidth: head.length === 2 ? 75 : 50 } },
    });
    y = doc.lastAutoTable.finalY + 9;
  }
  const pages = doc.getNumberOfPages();
  for (let i = 1; i <= pages; i++) {
    doc.setPage(i).setFont('helvetica', 'normal').setFontSize(8).setTextColor(120);
    doc.text(`Page ${i} of ${pages}`, doc.internal.pageSize.getWidth() - margin, doc.internal.pageSize.getHeight() - 8, { align: 'right' });
  }
  return doc;
}
