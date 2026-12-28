// Adds the portfolio header to a standalone app and shares its saved theme.
// Load in <head>. data-toggle="none" is for apps that have their own theme button.
(function () {
  var root = document.documentElement;
  var own = document.currentScript.getAttribute('data-toggle') === 'none';
  var saved = null;
  try { saved = localStorage.getItem('theme'); } catch (e) {}
  root.setAttribute('data-theme', saved === 'light' ? 'light' : 'dark');

  function remember() {
    try { localStorage.setItem('theme', root.getAttribute('data-theme')); } catch (e) {}
  }

  document.addEventListener('DOMContentLoaded', function () {
    var links = [['Experience', '../#experience'], ['Case studies', '../projects.html'], ['Finance', '../finance.html'],
      ['Business solutions', '../business-solutions.html'], ['Research', '../#research'], ['Contact', '../#contact'],
      ['Blog', 'https://qoutationoflife.blogspot.com/']];
    var header = document.createElement('header');
    header.className = 'pf-site';
    header.innerHTML = '<div><a class="pf-brand" href="../">Khumbulani Masuku<span>.</span></a><nav aria-label="Portfolio">' +
      links.map(function (l) { return '<a href="' + l[1] + '">' + l[0] + '</a>'; }).join('') +
      '<a class="pf-cv" href="../Khumbulani_Masuku_CV.pdf" download>CV</a></nav></div>';
    document.body.insertBefore(header, document.body.firstChild);

    if (own) {
      new MutationObserver(remember).observe(root, { attributes: true, attributeFilter: ['data-theme'] });
      return;
    }
    var btn = document.createElement('button');
    btn.type = 'button';
    function paint() {
      var light = root.getAttribute('data-theme') === 'light';
      btn.textContent = light ? 'Dark' : 'Light';
      btn.setAttribute('aria-label', 'Switch to ' + (light ? 'dark' : 'light') + ' theme');
    }
    btn.addEventListener('click', function () {
      root.setAttribute('data-theme', root.getAttribute('data-theme') === 'light' ? 'dark' : 'light');
      remember();
      paint();
      document.dispatchEvent(new Event('pf-theme'));
    });
    paint();
    header.querySelector('nav').appendChild(btn);
  });
})();
