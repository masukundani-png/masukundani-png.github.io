import { test } from 'node:test';
import assert from 'node:assert/strict';
import { DEFAULTS, loan, dealInputs, budget, runningCosts, priceVerdict, healthScore } from './finance.js';
import { toCsv, toPdf } from './report.js';

function report(over = {}, build = toCsv) {
  const s = { ...DEFAULTS, ...over };
  const deal = loan(dealInputs(s));
  const running = runningCosts(s);
  const carMonthly = deal.monthly + running;
  const bud = budget(s, carMonthly);
  const model = {
    price: deal.price, deal, running, carMonthly, bud,
    verdict: priceVerdict(deal.price, s.netPay), health: healthScore(s, deal, bud),
  };
  return build(s, model, [], '1 January 2027');
}

test('warns when cutting wants cannot reach 20% savings', () => {
  const out = report();
  assert.match(out, /Monthly amount to find to save 20%,5984/);
  assert.match(out, /Cutting wants alone will not do it/);
});

test('says to trim from wants, or nothing, when the target is in reach', () => {
  assert.match(report({ netPay: 40000, lockPrice: false }), /Trim needed to save 20%,("R [\d,]+ from wants"|None)/);
  assert.match(report({ netPay: 90000, lockPrice: false }), /Trim needed to save 20%,None/);
});

test('lists the fees behind the total cost', () => {
  const out = report();
  assert.match(out, /Initiation fee \(added to the loan\),1207/);
  assert.match(out, /Admin fee per month,69\r\nAdmin fees over the term,4140/);
  assert.match(report({ depositPct: 100 }), /Admin fees over the term,0\r/);
});

test('builds a PDF', () => {
  const doc = report({}, toPdf);
  assert.ok(doc.getNumberOfPages() >= 1);
  assert.match(doc.output(), /^%PDF-[\s\S]*Page 1 of/);
});
