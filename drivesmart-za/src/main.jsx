import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { Car, Wallet, GitCompare, ClipboardCheck, RotateCcw } from 'lucide-react';
import Header from './Header.jsx';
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
    <div className="min-h-screen lg:flex">
      <aside className="border-b border-line bg-surface lg:sticky lg:top-0 lg:flex lg:h-screen lg:w-60 lg:shrink-0 lg:flex-col lg:border-r lg:border-b-0">
        <div className="flex items-center justify-between gap-2 px-4 py-3">
          <h1 className="text-lg leading-tight font-bold">DriveSmart ZA<span className="block text-xs font-normal text-muted">Car Affordability &amp; Lifestyle Audit</span></h1>
        </div>
        <nav aria-label="Views" className="grid grid-cols-4 gap-1 px-2 pb-2 lg:grid-cols-1">
          {TABS.map((t) => (
            <button key={t.id} type="button" onClick={() => open(t.id)} aria-current={tab === t.id ? 'page' : undefined}
              className={`flex flex-col items-center gap-1 rounded-lg px-1 py-2 text-xs font-medium lg:flex-row lg:gap-3 lg:px-3 lg:text-sm ${tab === t.id ? 'bg-accent text-accent-ink' : 'text-muted hover:bg-soft'}`}>
              <t.icon className="h-4 w-4 shrink-0" aria-hidden />
              <span className="lg:hidden">{t.short}</span><span className="hidden lg:inline">{t.label}</span>
            </button>
          ))}
        </nav>
        <div className="hidden px-4 pb-4 text-xs text-muted lg:mt-auto lg:block">
          <p>Your figures stay in this browser. Planning estimates, not financial or credit advice.</p>
        </div>
      </aside>
      <div className="min-w-0 flex-1">
        <Header model={model} />
        <main className="mx-auto max-w-6xl p-4">
          <View s={s} set={set} model={model} />
          <footer className="mt-6 flex flex-wrap items-center justify-between gap-3 text-xs text-muted">
            <p>Figures are saved in this browser only. Planning estimates, not financial or credit advice: check rates, fees and quotes with your lender and insurer.</p>
            <button type="button" onClick={() => { if (confirm('Reset every figure and tick to the defaults?')) setState({ ...DEFAULTS }); }}
              className="inline-flex items-center gap-1.5 rounded-lg border border-line px-3 py-1.5 font-medium hover:bg-soft"><RotateCcw className="h-3.5 w-3.5" />Reset to defaults</button>
          </footer>
        </main>
      </div>
    </div>
  );
}

createRoot(document.getElementById('root')).render(<App />);
