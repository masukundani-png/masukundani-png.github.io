// Pure calculation logic. No React here, so it can be unit tested with node.

export const PRIME = 10.75;
export const INITIATION_DEFAULT = 1207;
export const ADMIN_DEFAULT = 69;
export const BANK_MIN_FINANCE = 75000;
export const MAX_BALLOON = 35;
export const TERMS = [36, 48, 60, 72];

export const DEFAULTS = {
  netPay: 30000,
  lockPrice: true,
  price: 120000,
  depositPct: 10,
  balloonPct: 0,
  rate: 11.75,
  term: 60,
  initiation: INITIATION_DEFAULT,
  adminFee: ADMIN_DEFAULT,
  insurance: 1500,
  fuel: 2500,
  kmMonth: 1200,
  kmPerLitre: 13,
  petrolPrice: 26.72,
  maintenance: 1000,
  licensing: 250,
  carYear: 2022,
  motorPlan: true,
  needs: [
    { id: 'rent', label: 'Rent / Bond', amount: 9000 },
    { id: 'utilities', label: 'Utilities & Prepaid Electricity', amount: 1500 },
    { id: 'groceries', label: 'Groceries', amount: 3500 },
    { id: 'medical', label: 'Medical Aid / Healthcare', amount: 1500 },
    { id: 'debt', label: 'Existing Debt Repayments', amount: 1000 },
  ],
  wants: [
    { id: 'dining', label: 'Dining Out & Food Delivery', amount: 1500 },
    { id: 'weekends', label: 'Weekend Outings, Events & Festivals', amount: 1500 },
    { id: 'fitness', label: 'Fitness, Races & Gear', amount: 800 },
    { id: 'subs', label: 'Subscriptions & Digital Services', amount: 500 },
    { id: 'care', label: 'Personal Care & Shopping', amount: 1000 },
  ],
  uberSpend: 1500,
  uberReplacedPct: 70,
  checklist: {},
};

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const pos = (v) => (Number.isFinite(v) && v > 0 ? v : 0);
export const sum = (rows) => rows.reduce((t, r) => t + pos(r.amount), 0);

export const effectivePrice = (s) => (s.lockPrice ? pos(s.netPay) * 4 : pos(s.price));

export function fuelEstimate(kmMonth, kmPerLitre, petrolPrice) {
  return kmPerLitre > 0 ? Math.round((pos(kmMonth) / kmPerLitre) * pos(petrolPrice)) : 0;
}

/**
 * Instalment loan paid monthly in arrears with an optional balloon (residual)
 * due together with the last instalment. Balloon % is of the purchase price.
 * A 100% deposit means a cash purchase: no loan and no credit fees.
 */
export function loan({ price, depositPct, balloonPct, rate, term, initiation, adminFee }) {
  const p = pos(price);
  const deposit = p * clamp(depositPct || 0, 0, 100) / 100;
  const isCash = p - deposit < 0.005;
  if (isCash) {
    return {
      isCash, price: p, deposit: p, financed: 0, balloon: 0, instalment: 0,
      adminFee: 0, initiation: 0, monthly: 0, totalInterest: 0, totalAdmin: 0,
      totalCost: p, term,
    };
  }
  const init = pos(initiation);
  const financed = p - deposit + init; // initiation fee added to the loan
  const balloon = Math.min(p * clamp(balloonPct || 0, 0, MAX_BALLOON) / 100, financed);
  const r = pos(rate) / 1200;
  const instalment = r === 0
    ? (financed - balloon) / term
    : (financed - balloon * Math.pow(1 + r, -term)) * r / (1 - Math.pow(1 + r, -term));
  const admin = pos(adminFee);
  const totalInterest = instalment * term + balloon - financed;
  return {
    isCash, price: p, deposit, financed, balloon, instalment,
    adminFee: admin, initiation: init, monthly: instalment + admin,
    totalInterest, totalAdmin: admin * term,
    totalCost: p + totalInterest + init + admin * term, term,
  };
}

export const runningCosts = (s) => pos(s.insurance) + pos(s.fuel) + pos(s.maintenance) + pos(s.licensing);

export function budget(s, carMonthly) {
  const net = pos(s.netPay);
  const needs = sum(s.needs);
  const uber = pos(s.uberSpend);
  const uberAfter = uber * (1 - clamp(s.uberReplacedPct || 0, 0, 100) / 100);
  const wantsBase = sum(s.wants);
  const before = { needs, wants: wantsBase + uber };
  const after = { needs: needs + carMonthly, wants: wantsBase + uberAfter };
  before.savings = net - before.needs - before.wants;
  after.savings = net - after.needs - after.wants;
  const target = net * 0.2;
  const trim = Math.max(0, target - after.savings);
  return {
    net, before, after, target, trim,
    trimmable: after.wants,
    uber, uberAfter, uberSaving: uber - uberAfter,
  };
}

export function priceVerdict(price, net) {
  if (!(net > 0)) return { ratio: Infinity, key: 'risk', label: 'High Risk' };
  const ratio = price / net;
  if (ratio <= 4.0001) return { ratio, key: 'good', label: 'Healthy' };
  if (ratio <= 6.0001) return { ratio, key: 'warn', label: 'Stretch' };
  return { ratio, key: 'risk', label: 'High Risk' };
}

// Linear score between a full-marks point and a zero point.
const scale = (v, full, zero) => clamp((zero - v) / (zero - full), 0, 1);

export function healthScore(s, deal, bud) {
  const net = bud.net;
  const price = deal.price;
  const carMonthly = deal.monthly + runningCosts(s);
  const ratio = net > 0 ? price / net : Infinity;
  const carShare = net > 0 ? carMonthly / net : 1;
  const savingsRate = net > 0 ? bud.after.savings / net : -1;

  let structure = 15;
  if (!deal.isCash) {
    if (s.balloonPct > 0) structure -= 3 + Math.round(s.balloonPct / 7);
    if (s.term > 60) structure -= 4;
    if (s.depositPct < 10) structure -= 4;
  }
  const parts = [
    { label: 'Price vs 4× pay', max: 30, points: Math.round(30 * scale(ratio, 4, 8)) },
    { label: 'Car cost share of pay', max: 25, points: Math.round(25 * scale(carShare, 0.2, 0.4)) },
    { label: 'Savings rate after car', max: 30, points: Math.round(30 * scale(savingsRate, 0.2, 0)) },
    { label: 'Deal structure', max: 15, points: Math.max(0, structure) },
  ];
  let score = parts.reduce((t, p) => t + p.points, 0);
  const caps = [];
  if (bud.after.savings < 0) { score = Math.min(score, 30); caps.push('Spending exceeds take-home pay (capped at 30)'); }
  if (!deal.isCash && !(s.insurance > 0)) { score = Math.min(score, 40); caps.push('Financed car without insurance (capped at 40)'); }
  if (net <= 0) score = 0;
  const key = score >= 70 ? 'good' : score >= 45 ? 'warn' : 'risk';
  const label = key === 'good' ? 'Healthy' : key === 'warn' ? 'Stretched' : 'At risk';
  return { score, key, label, parts, caps, carShare, savingsRate };
}

export function dealInputs(s, over = {}) {
  return {
    price: effectivePrice(s), depositPct: s.depositPct, balloonPct: s.balloonPct,
    rate: s.rate, term: s.term, initiation: s.initiation, adminFee: s.adminFee, ...over,
  };
}

export function scenarios(s, { rateShock = false, fuelShock = false } = {}) {
  const balloonPct = s.balloonPct > 0 ? s.balloonPct : 30;
  const list = [
    { id: 'current', name: 'Your deal', over: {} },
    { id: 'cash', name: '100% Cash', over: { depositPct: 100, balloonPct: 0, term: 60 } },
    { id: 'dep20', name: '20% Deposit (60 mo)', over: { depositPct: 20, balloonPct: 0, term: 60 } },
    { id: 'zero', name: 'Zero Deposit (60 mo)', over: { depositPct: 0, balloonPct: 0, term: 60 } },
    { id: 'balloon', name: `${balloonPct}% Balloon (60 mo)`, over: { balloonPct, term: 60 } },
  ];
  const fuel = pos(s.fuel) * (fuelShock ? 1.2 : 1);
  const stressed = { ...s, fuel };
  return list.map(({ id, name, over }) => {
    const inputs = dealInputs(s, over);
    if (rateShock) inputs.rate += 2;
    const deal = loan(inputs);
    const running = runningCosts(stressed);
    const monthly = deal.monthly + running;
    const bud = budget(stressed, monthly);
    return {
      id, name, deal, running, monthly,
      buffer: bud.after.savings,
      upfront: deal.deposit,
      runningTotal: running * deal.term,
    };
  });
}
