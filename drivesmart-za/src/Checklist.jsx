import React, { useState } from 'react';
import { Copy, Download } from 'lucide-react';
import { Card, Segmented, Note } from './ui.jsx';
import { CHECKS, thresholdText, toMarkdown, toCsv } from './report.js';
import { categories } from './CashFlow.jsx';

async function copyText(text, box) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    box?.focus();
    box?.select();
    return document.execCommand('copy');
  }
}

export default function Checklist({ s, set, model }) {
  const [format, setFormat] = useState('md');
  const [message, setMessage] = useState('');
  const box = React.useRef(null);
  const date = new Date().toLocaleDateString('en-ZA', { year: 'numeric', month: 'long', day: 'numeric' });
  const report = (format === 'md' ? toMarkdown : toCsv)(s, model, categories(s, model), date);
  const done = CHECKS.filter((c) => s.checklist[c.id]).length;

  const copy = async () => setMessage((await copyText(report, box.current)) ? 'Copied to the clipboard.' : 'Copy was blocked. Select the text below and copy it.');
  const download = () => {
    const url = URL.createObjectURL(new Blob([format === 'csv' ? '\uFEFF' + report : report], { type: format === 'md' ? 'text/markdown' : 'text/csv' }));
    const a = Object.assign(document.createElement('a'), { href: url, download: `drivesmart-report.${format}` });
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
        <div className="mb-3 flex flex-wrap items-center gap-2">
          <Segmented label="Report format" options={[{ label: 'Markdown', value: 'md' }, { label: 'CSV', value: 'csv' }]} value={format} onChange={(v) => { setFormat(v); setMessage(''); }} />
          <button type="button" onClick={copy} className="inline-flex items-center gap-1.5 rounded-lg bg-accent px-3 py-1.5 text-sm font-semibold text-accent-ink"><Copy className="h-4 w-4" />Copy summary report</button>
          <button type="button" onClick={download} className="inline-flex items-center gap-1.5 rounded-lg border border-line px-3 py-1.5 text-sm font-medium hover:bg-soft"><Download className="h-4 w-4" />Download</button>
        </div>
        <p role="status" className="mb-2 min-h-5 text-sm font-medium">{message}</p>
        <textarea ref={box} readOnly value={report} aria-label="Report preview" rows={22} className="w-full rounded-lg border border-line bg-soft p-3 font-mono text-xs" />
      </Card>
    </div>
  );
}
