import React, { useState } from 'react';

// The same header as the portfolio pages, sharing their saved theme choice.
const LINKS = [
  ['Experience', '../#experience'], ['Case studies', '../projects.html'], ['Finance', '../finance.html'],
  ['Business solutions', '../business-solutions.html'], ['Research', '../#research'], ['Contact', '../#contact'],
];

export default function SiteHeader() {
  const [light, setLight] = useState(() => document.documentElement.getAttribute('data-theme') === 'light');
  const [open, setOpen] = useState(false);
  const toggle = () => {
    if (light) document.documentElement.removeAttribute('data-theme');
    else document.documentElement.setAttribute('data-theme', 'light');
    try { localStorage.setItem('theme', light ? 'dark' : 'light'); } catch { /* not persisted */ }
    setLight(!light);
  };
  return (
    <header className="border-b border-line">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-x-6 px-5 py-3">
        <a href="../" className="font-serif text-xl font-semibold text-heading">Khumbulani Masuku<span className="text-accent">.</span></a>
        <button type="button" onClick={() => setOpen(!open)} aria-expanded={open} aria-controls="site-nav" className="border border-line px-3 py-1.5 text-sm font-medium lg:hidden">Menu</button>
        <nav id="site-nav" aria-label="Main" className={`${open ? 'flex' : 'hidden'} w-full flex-col items-start gap-3 pt-3 text-sm lg:flex lg:w-auto lg:flex-row lg:items-center lg:gap-5 lg:pt-0`}>
          {LINKS.map(([label, href]) => <a key={label} href={href} className="text-muted hover:text-heading">{label}</a>)}
          <a href="https://qoutationoflife.blogspot.com/" rel="noopener" className="text-muted hover:text-heading">Blog</a>
          <a href="../Khumbulani_Masuku_CV.pdf" download className="border border-heading px-3 py-1.5 font-medium text-heading">CV</a>
          <button type="button" onClick={toggle} aria-label={`Switch to ${light ? 'dark' : 'light'} theme`} className="border border-line px-3 py-1.5 font-medium">{light ? 'Dark' : 'Light'}</button>
        </nav>
      </div>
    </header>
  );
}
