// Mobile menu toggle. The page works without this script: the menu is simply always visible.
(function () {
  var btn = document.querySelector('.menu');
  var nav = document.getElementById('nav');
  if (!btn || !nav) return;
  document.documentElement.classList.add('js');
  btn.addEventListener('click', function () {
    var open = btn.getAttribute('aria-expanded') === 'true';
    btn.setAttribute('aria-expanded', String(!open));
  });
  nav.addEventListener('click', function (e) {
    if (e.target.closest('a')) btn.setAttribute('aria-expanded', 'false');
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') btn.setAttribute('aria-expanded', 'false');
  });
})();

// Theme toggle: black by default, light on request. The choice is remembered on this device.
(function () {
  var btn = document.querySelector('.theme-toggle');
  if (!btn) return;
  var root = document.documentElement;
  var meta = document.querySelector('meta[name="theme-color"]');
  function paint() {
    var light = root.getAttribute('data-theme') === 'light';
    btn.textContent = light ? 'Dark' : 'Light';
    btn.setAttribute('aria-label', light ? 'Switch to dark theme' : 'Switch to light theme');
    btn.setAttribute('aria-pressed', String(light));
    if (meta) meta.setAttribute('content', light ? '#0F1B2D' : '#000000');
  }
  btn.addEventListener('click', function () {
    var light = root.getAttribute('data-theme') === 'light';
    if (light) root.removeAttribute('data-theme'); else root.setAttribute('data-theme', 'light');
    try { localStorage.setItem('theme', light ? 'dark' : 'light'); } catch (e) {}
    paint();
  });
  paint();
})();
