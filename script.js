// Figure 1 — les quatre combinaisons variables × connexions
(function () {
  var fig = document.getElementById('fig-combine');
  var out = document.getElementById('verdict');
  if (!fig || !out) return;

  var state = { v: '1', c: '1' };
  var cases = {
    '11': ['ok', "C'est de l'intelligence.",
      "Des informations justes, reliées avec justesse : la pensée qui en sort est fiable."],
    '01': ['ko', "Ce n'est pas de l'intelligence.",
      "Le raisonnement est rigoureux, mais il s'exerce sur des informations fausses. Il mène donc, logiquement, à des conclusions fausses."],
    '10': ['ko', "Ce n'est pas de l'intelligence.",
      "Le savoir est exact, mais mal relié. Il reste à l'état de culture et ne produit pas de pensée nouvelle."],
    '00': ['ko', "Ce n'est pas de l'intelligence.",
      "Des informations fausses, mal reliées : rien de fiable ne peut en sortir."]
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
