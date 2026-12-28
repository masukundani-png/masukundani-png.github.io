// Bundles src/ into one self-contained index.html that opens from disk or any static host.
import { build } from 'esbuild';
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync, rmSync } from 'node:fs';

const js = (await build({
  entryPoints: ['src/main.jsx'], bundle: true, minify: true, write: false, format: 'iife', jsx: 'automatic',
  define: { 'process.env.NODE_ENV': '"production"' }, legalComments: 'none',
  // Only used by jsPDF's HTML and SVG helpers, which the report does not call.
  external: ['html2canvas', 'dompurify', 'canvg'],
})).outputFiles[0].text.replace(/<\/script/gi, '<\\/script');

execFileSync('npx', ['tailwindcss', '-i', 'src/styles.css', '-o', '.tmp.css', '--minify'], { stdio: 'inherit' });
const css = readFileSync('.tmp.css', 'utf8');
rmSync('.tmp.css');

const title = 'DriveSmart ZA — Car Affordability & Lifestyle Audit';
const description = 'Check whether a car fits your South African budget: finance, balloon payments, running costs, 50/30/20 cash flow, stress tests and a used-car checklist.';
const url = 'https://masukundani-png.github.io/drivesmart-za/';

writeFileSync('index.html', `<!DOCTYPE html>
<!-- Built from src/ by build.mjs. Do not edit by hand. -->
<html lang="en-ZA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title}</title>
<meta name="description" content="${description}">
<meta property="og:type" content="website">
<meta property="og:title" content="${title}">
<meta property="og:description" content="${description}">
<meta property="og:url" content="${url}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%231e5fbf'/%3E%3Cpath d='M7 19l2-7h14l2 7v5h-4v-2H11v2H7z' fill='white'/%3E%3C/svg%3E">
<meta name="theme-color" content="#000000">
<script>try{if(localStorage.getItem("theme")==="light")document.documentElement.setAttribute("data-theme","light")}catch(e){}</script>
<style>${css}</style>
</head>
<body>
<div id="root"></div>
<noscript>DriveSmart ZA needs JavaScript.</noscript>
<script>${js}</script>
</body>
</html>
`);
console.log('Wrote index.html');
