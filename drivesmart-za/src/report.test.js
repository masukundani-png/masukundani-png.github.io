import { test } from 'node:test';
import assert from 'node:assert/strict';
import { DEFAULTS, loan, dealInputs, budget, runningCosts, priceVerdict, healthScore } from './finance.js';
import { toMarkdown } from './report.js';

function report(over = {}) {
  const s = { ...DEFAULTS, ...over };
  const deal = loan(dealInputs(s));
  const running = runningCosts(s);
  const carMonthly = deal.monthly + running;
  const bud = budget(s, carMonthly);
  const model = {
    price: deal.price, deal, running, carMonthly, bud,
    verdict: priceVerdict(deal.price, s.netPay), health: healthScore(s, deal, bud),
  };
  return toMarkdown(s, model, [], '1 January 2027');
}

test('warns when cutting wants cannot reach 20% savings', () => {
  const out = report();
  assert.match(out, /Monthly amount to find to save 20% \| R 5,984/);
  assert.match(out, /Cutting wants alone will not do it/);
});

test('says to trim from wants, or nothing, when the target is in reach', () => {
  assert.match(report({ netPay: 40000, lockPrice: false }), /Trim needed to save 20% \| (R [\d,]+ from wants|None)/);
  assert.match(report({ netPay: 90000, lockPrice: false }), /Trim needed to save 20% \| None/);
});

test('lists the fees behind the total cost', () => {
  const out = report();
  assert.match(out, /Initiation fee \(added to the loan\) \| R 1,207/);
  assert.match(out, /Admin fees over the term \| R 4,140 \(R 69 a month\)/);
  assert.match(report({ depositPct: 100 }), /Admin fees over the term \| R 0 \|/);
});
