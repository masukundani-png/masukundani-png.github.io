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
