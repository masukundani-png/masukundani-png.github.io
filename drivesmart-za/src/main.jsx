import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { Car, Wallet, GitCompare, ClipboardCheck, RotateCcw } from 'lucide-react';
import Header from './Header.jsx';
import SiteHeader from './SiteHeader.jsx';
import Configurator from './Configurator.jsx';
import CashFlow from './CashFlow.jsx';
import Scenarios from './Scenarios.jsx';
import Checklist from './Checklist.jsx';
import { load, save } from './state.js';
import { DEFAULTS, effectivePrice, loan, dealInputs, runningCosts, budget, priceVerdict, healthScore } from './finance.js';

const TABS = [
  { id: 'vehicle', label: 'Vehicle & Financing', short: 'Vehicle', icon: Car, view: Configurator },
  { id: 'cashflow', label: 'Lifestyle & Cash Flow', short: 'Cash flow', icon: Wallet, view: CashFlow },
  { id: 'scenarios', label: 'Scenarios & Stress Test', short: 'Scenarios', icon: GitCompare, view: Scenarios },
  { id: 'checklist', label: 'Checklist & Export', short: 'Checklist', icon: ClipboardCheck, view: Checklist },
];

function buildModel(s) {
  const price = effectivePrice(s);
  const deal = loan(dealInputs(s));
  const running = runningCosts(s);
  const carMonthly = deal.monthly + running;
  const bud = budget(s, carMonthly);
  return { price, deal, running, carMonthly, bud, verdict: priceVerdict(price, s.netPay), health: healthScore(s, deal, bud) };
}

const fromHash = () => TABS.find((t) => `#${t.id}` === location.hash)?.id ?? TABS[0].id;

function App() {
  const [s, setState] = useState(load);
  const [tab, setTab] = useState(fromHash);
  useEffect(() => save(s), [s]);
  useEffect(() => {
    const sync = () => setTab(fromHash());
    addEventListener('hashchange', sync);
    return () => removeEventListener('hashchange', sync);
  }, []);
  const set = (patch) => setState((prev) => ({ ...prev, ...patch }));
  const model = buildModel(s);
  const View = TABS.find((t) => t.id === tab).view;
  const open = (id) => { history.replaceState(null, '', `#${id}`); setTab(id); scrollTo(0, 0); };

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <div className="mx-auto max-w-6xl px-5 pt-10 sm:pt-14">
        <h1 className="text-4xl leading-tight font-medium sm:text-5xl">DriveSmart ZA</h1>
        <p className="mt-3 max-w-2xl text-muted">Can this car fit your budget? Enter your pay and the deal, then check your cash flow, stress-test it and download the report.</p>
        <nav aria-label="Views" className="mt-8 grid grid-cols-4 border-b border-line sm:flex sm:gap-8">
          {TABS.map((t) => (
            <button key={t.id} type="button" onClick={() => open(t.id)} aria-current={tab === t.id ? 'page' : undefined}
              className={`-mb-px flex flex-col items-center gap-1 border-b-2 py-3 text-xs font-medium sm:flex-row sm:gap-2 sm:text-sm ${tab === t.id ? 'border-accent text-heading' : 'border-transparent text-muted hover:text-heading'}`}>
              <t.icon className="h-4 w-4 shrink-0" aria-hidden />
              <span className="lg:hidden">{t.short}</span><span className="hidden lg:inline">{t.label}</span>
            </button>
          ))}
        </nav>
      </div>
      <Header model={model} />
      <main className="mx-auto max-w-6xl px-5 py-6">
        <View s={s} set={set} model={model} />
        <footer className="mt-10 flex flex-wrap items-center justify-between gap-3 border-t border-line pt-5 text-xs text-muted">
          <p>Figures are saved in this browser only. Planning estimates, not financial or credit advice: check rates, fees and quotes with your lender and insurer.</p>
          <button type="button" onClick={() => { if (confirm('Reset every figure and tick to the defaults?')) setState({ ...DEFAULTS }); }}
            className="inline-flex items-center gap-1.5 rounded-lg border border-line px-3 py-1.5 font-medium hover:bg-soft"><RotateCcw className="h-3.5 w-3.5" />Reset to defaults</button>
        </footer>
      </main>
    </div>
  );
}

createRoot(document.getElementById('root')).render(<App />);
