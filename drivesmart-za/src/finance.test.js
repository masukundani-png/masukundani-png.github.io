import { test } from 'node:test';
import assert from 'node:assert/strict';
import { DEFAULTS, loan, dealInputs, budget, runningCosts, scenarios, priceVerdict, healthScore, fuelEstimate } from './finance.js';

// Simulate the loan month by month, independently of the closed-form formula.
function amortise(d, rate) {
  let bal = d.financed, interest = 0;
  for (let m = 0; m < d.term; m++) {
    const i = bal * rate / 1200;
    interest += i;
    bal += i - d.instalment;
  }
  return { bal, interest };
}

test('instalment leaves exactly the balloon owing and interest matches', () => {
  for (const term of [36, 48, 60, 72]) for (const balloonPct of [0, 20, 35]) {
    const d = loan(dealInputs(DEFAULTS, { term, balloonPct }));
    const { bal, interest } = amortise(d, DEFAULTS.rate);
    assert.ok(Math.abs(bal - d.balloon) < 0.01, `balance ${bal} vs balloon ${d.balloon}`);
    assert.ok(Math.abs(interest - d.totalInterest) < 0.01);
  }
});

test('total cost equals every rand paid', () => {
  const d = loan(dealInputs(DEFAULTS, { balloonPct: 30 }));
  const paid = d.deposit + d.instalment * d.term + d.balloon + d.adminFee * d.term;
  assert.ok(Math.abs(paid - d.totalCost) < 0.01);
});

test('default deal', () => {
  const d = loan(dealInputs(DEFAULTS));
  assert.equal(d.price, 120000);
  assert.equal(d.deposit, 12000);
  assert.equal(d.financed, 109207);
  assert.equal(Math.round(d.instalment), 2415);
});

test('cash and zero-rate edge cases', () => {
  const cash = loan(dealInputs(DEFAULTS, { depositPct: 100 }));
  assert.equal(cash.monthly, 0);
  assert.equal(cash.totalCost, 120000);
  const free = loan(dealInputs(DEFAULTS, { rate: 0, initiation: 0 }));
  assert.equal(free.instalment, 108000 / 60);
  assert.equal(free.totalInterest, 0);
});

test('budget adds up and e-hailing is offset', () => {
  const car = loan(dealInputs(DEFAULTS)).monthly + runningCosts(DEFAULTS);
  const b = budget(DEFAULTS, car);
  assert.equal(b.before.needs + b.before.wants + b.before.savings, 30000);
  assert.ok(Math.abs(b.after.needs + b.after.wants + b.after.savings - 30000) < 1e-6);
  assert.ok(Math.abs(b.uberSaving - 1050) < 1e-9);
  assert.ok(Math.abs(b.trim - (6000 - b.after.savings)) < 1e-6);
});

test('price bands', () => {
  assert.equal(priceVerdict(120000, 30000).key, 'good');
  assert.equal(priceVerdict(123000, 30000).key, 'warn');
  assert.equal(priceVerdict(180000, 30000).key, 'warn');
  assert.equal(priceVerdict(181000, 30000).key, 'risk');
  assert.equal(priceVerdict(1, 0).key, 'risk');
});

test('stress test only makes things worse', () => {
  const base = scenarios(DEFAULTS), hit = scenarios(DEFAULTS, { rateShock: true, fuelShock: true });
  base.forEach((b, i) => assert.ok(hit[i].buffer < b.buffer));
  const cashBase = base[1], cashHit = hit[1];
  assert.ok(Math.abs(cashBase.buffer - cashHit.buffer - 500) < 1e-6);
});

test('health score is bounded and capped on a deficit', () => {
  const broke = { ...DEFAULTS, netPay: 15000 };
  const d = loan(dealInputs(broke));
  const h = healthScore(broke, d, budget(broke, d.monthly + runningCosts(broke)));
  assert.ok(h.score >= 0 && h.score <= 30);
});

test('fuel helper', () => {
  assert.equal(fuelEstimate(1200, 13, 26.72), 2466);
  assert.equal(fuelEstimate(1200, 0, 26.72), 0);
});
