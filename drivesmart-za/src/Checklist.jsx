import React from 'react';
import { Download } from 'lucide-react';
import { Card, Note } from './ui.jsx';
import { CHECKS, thresholdText, toPdf, toCsv } from './report.js';
import { categories } from './CashFlow.jsx';

export default function Checklist({ s, set, model }) {
  const done = CHECKS.filter((c) => s.checklist[c.id]).length;

  const download = (format) => {
    const date = new Date().toLocaleDateString('en-ZA', { year: 'numeric', month: 'long', day: 'numeric' });
    const args = [s, model, categories(s, model), date];
    if (format === 'pdf') return toPdf(...args).save('drivesmart-report.pdf');
    // The byte order mark makes Excel read the file as UTF-8.
    const url = URL.createObjectURL(new Blob(['\uFEFF' + toCsv(...args)], { type: 'text/csv' }));
    const a = Object.assign(document.createElement('a'), { href: url, download: 'drivesmart-report.csv' });
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };

  return (
    <div className="grid items-start gap-4 lg:grid-cols-2">
      <Card title="Before you buy a used car" subtitle={`${done} of ${CHECKS.length} done`}>
        <div className="mb-4 h-2 rounded-full bg-soft"><div className="h-full rounded-full bg-accent transition-all" style={{ width: `${done / CHECKS.length * 100}%` }} /></div>
        <ul className="space-y-2">
          {CHECKS.map((c) => (
            <li key={c.id}>
              <label className="flex cursor-pointer gap-3 rounded-xl border border-line p-3 hover:bg-soft">
                <input type="checkbox" checked={!!s.checklist[c.id]} onChange={(e) => set({ checklist: { ...s.checklist, [c.id]: e.target.checked } })} className="mt-0.5 h-5 w-5 shrink-0" />
                <span>
                  <span className="block text-sm font-semibold">{c.title}</span>
                  <span className="block text-sm text-muted">{c.detail}</span>
                  {c.id === 'threshold' && <span className="mt-1 block text-sm font-medium">{thresholdText(model.deal)}</span>}
                </span>
              </label>
            </li>
          ))}
        </ul>
        {done === CHECKS.length && <div className="mt-3"><Note tone="good">All checks ticked. Read the credit agreement and its total cost before signing.</Note></div>}
      </Card>

      <Card title="Summary export" subtitle="Your numbers, verdict and monthly budget">
        <div className="flex flex-wrap gap-2">
          <button type="button" onClick={() => download('pdf')} className="inline-flex items-center gap-1.5 rounded-lg bg-accent px-3 py-1.5 text-sm font-semibold text-accent-ink"><Download className="h-4 w-4" />Download PDF</button>
          <button type="button" onClick={() => download('csv')} className="inline-flex items-center gap-1.5 rounded-lg border border-line px-3 py-1.5 text-sm font-medium hover:bg-soft"><Download className="h-4 w-4" />Download CSV</button>
        </div>
      </Card>
    </div>
  );
}
