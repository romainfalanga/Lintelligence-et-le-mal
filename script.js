// Figure 1 — les quatre combinaisons variables × connexions
(function () {
  var fig = document.getElementById('fig-combine');
  var out = document.getElementById('verdict');
  if (!fig || !out) return;

  var state = { v: '1', c: '1' };
  var cases = {
    '11': ['ok', "C'est de l'intelligence.",
      "Je pars de choses vraies et je les relie bien. Ce que j'en tire tient debout."],
    '01': ['ko', "Ce n'est pas de l'intelligence.",
      "Je raisonne très bien, mais sur du faux. Un bon raisonnement ne corrige pas ce qu'on lui donne au départ."],
    '10': ['ko', "Ce n'est pas de l'intelligence.",
      "Je sais beaucoup de choses justes, mais je les relie mal. C'est de la culture, pas encore de l'intelligence."],
    '00': ['ko', "Ce n'est pas de l'intelligence.",
      "Ni le stock ni la manière de s'en servir ne sont bons. Il n'y a rien sur quoi s'appuyer."]
  };

  function render() {
    var c = cases[state.v + state.c];
    out.className = 'verdict ' + c[0];
    out.innerHTML = '';
    var b = document.createElement('b');
    b.textContent = c[1];
    out.appendChild(b);
    out.appendChild(document.createTextNode(c[2]));
    fig.querySelectorAll('button').forEach(function (btn) {
      btn.setAttribute('aria-pressed', String(state[btn.dataset.k] === btn.dataset.v));
    });
  }

  fig.addEventListener('click', function (e) {
    var btn = e.target.closest('button');
    if (!btn) return;
    state[btn.dataset.k] = btn.dataset.v;
    render();
  });

  render();
})();

// Figure 2 — la portée grandit des deux côtés à la fois
(function () {
  var input = document.getElementById('largeur');
  var bien = document.getElementById('arc-bien');
  var mal = document.getElementById('arc-mal');
  if (!input || !bien || !mal) return;

  var cx = 260, cy = 150;

  function render() {
    var r = 14 + (Number(input.value) / 100) * 126;
    var x0 = cx - r, x1 = cx + r;
    bien.setAttribute('d', 'M' + x0 + ' ' + cy + ' A' + r + ' ' + r + ' 0 0 1 ' + x1 + ' ' + cy + ' Z');
    mal.setAttribute('d', 'M' + x0 + ' ' + cy + ' A' + r + ' ' + r + ' 0 0 0 ' + x1 + ' ' + cy + ' Z');
  }

  input.addEventListener('input', render);
  render();
})();
