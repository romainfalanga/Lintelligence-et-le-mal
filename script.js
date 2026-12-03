(function () {
  'use strict';

  var NS = 'http://www.w3.org/2000/svg';

  function el(name, attrs, parent) {
    var node = document.createElementNS(NS, name);
    for (var k in attrs) node.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(node);
    return node;
  }

  function svgOf(id) {
    var fig = document.getElementById(id);
    return fig ? fig.querySelector('svg') : null;
  }

  function plural(n, one, many) { return n + ' ' + (n > 1 ? many : one); }

  // ── Partie 1 : relier des variables pour créer des idées ──
  (function () {
    var svg = svgOf('fig-reseau');
    var status = document.getElementById('reseau-status');
    var btnFaux = document.getElementById('reseau-faux');
    var btnReset = document.getElementById('reseau-reset');
    if (!svg) return;

    var N = 6, cx = 260, cy = 160, rx = 190, ry = 115;
    var FALSE_IDX = [1, 4];
    var withFalse = false;
    var selected = -1;
    var links = [];           // "i-j" avec i<j
    var gLinks = el('g', {}, svg);
    var gIdeas = el('g', {}, svg);
    var gNodes = el('g', {}, svg);
    var pts = [];
    var circles = [];

    for (var i = 0; i < N; i++) {
      var a = -Math.PI / 2 + (i * 2 * Math.PI) / N;
      pts.push({ x: cx + rx * Math.cos(a), y: cy + ry * Math.sin(a) });
    }

    function isFalse(i) { return withFalse && FALSE_IDX.indexOf(i) !== -1; }

    pts.forEach(function (p, i) {
      var c = el('circle', { cx: p.x, cy: p.y, r: 17, 'class': 'var' }, gNodes);
      circles.push(c);
      var hit = el('circle', { cx: p.x, cy: p.y, r: 38, 'class': 'hit', tabindex: 0, role: 'button', 'aria-label': 'Variable ' + (i + 1) }, gNodes);
      hit.addEventListener('click', function () { pick(i); });
      hit.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(i); }
      });
    });

    function pick(i) {
      if (selected === -1) { selected = i; }
      else if (selected === i) { selected = -1; }
      else {
        var key = Math.min(selected, i) + '-' + Math.max(selected, i);
        if (links.indexOf(key) === -1) links.push(key);
        selected = -1;
      }
      render();
    }

    function render() {
      gLinks.innerHTML = '';
      gIdeas.innerHTML = '';
      var wrong = 0;
      links.forEach(function (key) {
        var ij = key.split('-').map(Number);
        var p = pts[ij[0]], q = pts[ij[1]];
        var bad = isFalse(ij[0]) || isFalse(ij[1]);
        if (bad) wrong++;
        el('line', { x1: p.x, y1: p.y, x2: q.x, y2: q.y, 'class': 'link' + (bad ? ' bad' : '') }, gLinks);
        var t = 0.42;
        el('circle', { cx: p.x + (q.x - p.x) * t, cy: p.y + (q.y - p.y) * t, r: 9, 'class': 'idea' + (bad ? ' bad' : '') }, gIdeas);
      });
      circles.forEach(function (c, i) {
        c.setAttribute('class', 'var' + (isFalse(i) ? ' bad' : '') + (selected === i ? ' sel' : ''));
      });

      var total = (N * (N - 1)) / 2;
      var msg;
      if (!links.length) {
        msg = selected === -1
          ? 'Touchez une variable, puis une autre, pour les relier.'
          : 'Touchez maintenant une deuxième variable.';
      } else {
        msg = plural(links.length, 'idée créée', 'idées créées') + ' sur ' + total + ' possibles';
        msg += wrong ? ', dont ' + plural(wrong, 'fausse', 'fausses') + '.' : ', toutes justes.';
      }
      status.textContent = msg;
      btnFaux.textContent = withFalse ? 'Rendre toutes les variables justes' : 'Rendre deux variables fausses';
    }

    btnFaux.addEventListener('click', function () { withFalse = !withFalse; render(); });
    btnReset.addEventListener('click', function () { links = []; selected = -1; withFalse = false; render(); });
    render();
  })();

  // ── Partie 2 : la portée grandit des deux côtés à la fois ──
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

  // ── Partie 3 : agir pour soi seul ou en tenant compte des autres ──
  (function () {
    var svg = svgOf('fig-choix');
    var status = document.getElementById('choix-status');
    var bMoi = document.getElementById('choix-moi');
    var bTous = document.getElementById('choix-tous');
    var bReset = document.getElementById('choix-reset');
    if (!svg) return;

    var MAX = 12, X0 = 24, X1 = 500, Y0 = 228, Y1 = 18;
    var self, env, acts;

    function clamp(v) { return Math.max(0, Math.min(100, v)); }
    function x(i) { return X0 + (i * (X1 - X0)) / MAX; }
    function y(v) { return Y0 - (v / 100) * (Y0 - Y1); }

    function reset() { self = [50]; env = [50]; acts = []; render(); }

    function act(kind) {
      if (acts.length >= MAX) return;
      var s = self[self.length - 1], e = env[env.length - 1];
      if (kind === 'moi') { s += 12; e -= 10; } else { s += 4; e += 8; }
      e = clamp(e);
      s = clamp(s + 0.25 * (e - s));   // le bien-être suit peu à peu l'état de l'environnement
      self.push(s); env.push(e); acts.push(kind);
      render();
    }

    function path(arr) {
      return arr.map(function (v, i) { return (i ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(v).toFixed(1); }).join(' ');
    }

    function render() {
      svg.innerHTML = '';
      el('line', { x1: X0, y1: Y0, x2: X1, y2: Y0, 'class': 'axis' }, svg);
      el('line', { x1: X0, y1: y(50), x2: X1, y2: y(50), 'class': 'grid' }, svg);
      el('path', { d: path(env), 'class': 'curve env' }, svg);
      el('path', { d: path(self), 'class': 'curve self' }, svg);
      self.forEach(function (v, i) {
        var cls = i === 0 ? 'pt' : 'pt ' + (acts[i - 1] === 'moi' ? 'bad' : 'good');
        el('circle', { cx: x(i), cy: y(v), r: 6, 'class': cls }, svg);
      });
      el('circle', { cx: x(env.length - 1), cy: y(env[env.length - 1]), r: 5, 'class': 'pt envpt' }, svg);

      var n = acts.length;
      var s = Math.round(self[n]), e = Math.round(env[n]);
      var msg;
      if (!n) msg = 'Au départ, votre bien-être et l’harmonie de votre environnement sont au même niveau.';
      else {
        msg = 'Étape ' + n + ' sur ' + MAX + '. Bien-être : ' + s + ' sur 100. Environnement : ' + e + ' sur 100.';
        if (n >= MAX) msg += ' Fin de la simulation.';
      }
      status.textContent = msg;
      bMoi.disabled = bTous.disabled = n >= MAX;
    }

    bMoi.addEventListener('click', function () { act('moi'); });
    bTous.addEventListener('click', function () { act('tous'); });
    bReset.addEventListener('click', reset);
    reset();
  })();

  // ── Partie 4 : selon le risque de souffrir, combien restent harmonieux ──
  (function () {
    var svg = svgOf('fig-population');
    var status = document.getElementById('population-status');
    var input = document.getElementById('risque');
    if (!svg || !input) return;

    var seed = 7;
    function rand() { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }

    var dots = [];
    for (var row = 0; row < 5; row++) {
      for (var col = 0; col < 20; col++) {
        dots.push({
          resist: 0.05 + 0.95 * rand(),
          node: el('circle', { cx: 22.5 + col * 25, cy: 22.5 + row * 25, r: 8.5, 'class': 'person' }, svg)
        });
      }
    }

    function render() {
      var risk = (Number(input.value) / 100) * 0.95;
      var selfish = 0;
      dots.forEach(function (d) {
        var bad = d.resist < risk;
        if (bad) selfish++;
        d.node.setAttribute('class', 'person' + (bad ? ' bad' : ''));
      });
      var harm = dots.length - selfish;
      status.textContent = harm === dots.length
        ? 'Les 100 personnes gardent une intelligence harmonieuse.'
        : plural(harm, 'personne garde', 'personnes gardent') + ' une intelligence harmonieuse. ' +
          plural(selfish, 'pense', 'pensent') + ' d’abord à ' + (selfish > 1 ? 'elles' : 'elle') + '.';
    }

    input.addEventListener('input', render);
    render();
  })();

  // ── Partie 5 : les chaînes de désirs ──
  function chain(figId, opts) {
    var svg = svgOf(figId);
    var status = document.getElementById(opts.statusId);
    var bReset = document.getElementById(opts.resetId);
    if (!svg) return;

    var n = opts.count, W = 520, cy = 55;
    var step = W / n;
    var s, visited;
    var nodes = [];

    el('line', { x1: step / 2, y1: cy, x2: W - step / 2, y2: cy, 'class': 'chain-line' }, svg);
    for (var i = 0; i < n; i++) {
      (function (i) {
        var cx = step / 2 + i * step;
        var c = el('circle', { cx: cx, cy: cy, r: 6, 'class': 'desire ' + opts.tone(i) }, svg);
        var hit = el('circle', { cx: cx, cy: cy, r: Math.min(36, step / 2), 'class': 'hit', tabindex: 0, role: 'button', 'aria-label': opts.label(i) }, svg);
        hit.addEventListener('click', function () { pick(i); });
        hit.addEventListener('keydown', function (e) {
          if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(i); }
        });
        nodes.push(c);
      })(i);
    }

    function has(i) { return i >= 0 && i < n && s[i] > 0.06; }
    function reachable(i) { return has(i) || has(i - 1) || has(i + 1); }

    function reset() {
      s = []; for (var i = 0; i < n; i++) s.push(i === opts.start ? 1 : 0);
      render(opts.intro);
    }

    function pick(i) {
      if (!reachable(i)) { render('Ce désir est trop éloigné de ceux que vous avez déjà. Passez par les étapes intermédiaires.'); return; }
      s[i] += 0.5;
      var total = s.reduce(function (a, b) { return a + b; }, 0);
      s = s.map(function (v) { return v / total; });
      render(opts.message(s));
    }

    function render(msg) {
      nodes.forEach(function (c, i) {
        var on = s[i] > 0.02;
        c.setAttribute('r', on ? (7 + 27 * Math.sqrt(s[i])).toFixed(1) : 7);
        c.setAttribute('class', 'desire ' + opts.tone(i) + (on ? '' : ' off') + (!on && reachable(i) ? ' near' : ''));
      });
      status.textContent = msg;
    }

    bReset.addEventListener('click', reset);
    reset();
  }

  chain('fig-chaine', {
    count: 4, start: 0, statusId: 'chaine-status', resetId: 'chaine-reset',
    tone: function () { return 'ink'; },
    label: function (i) { return ['Jeux vidéo', 'Jeux de stratégie', 'Dames', 'Échecs'][i]; },
    intro: 'Au départ, la personne aime seulement les jeux vidéo. Essayez de toucher directement les échecs, puis avancez pas à pas.',
    message: function (s) {
      if (s[3] > 0.5) return 'La personne aime maintenant surtout les échecs, et son goût pour les jeux vidéo a diminué.';
      if (s[3] > 0.06) return 'La personne commence à apprécier les échecs.';
      return 'Continuez d’avancer vers les échecs, une étape à la fois.';
    }
  });

  chain('fig-direction', {
    count: 7, start: 3, statusId: 'direction-status', resetId: 'direction-reset',
    tone: function (i) { return i < 3 ? 'bad' : i > 3 ? 'good' : 'ink'; },
    label: function (i) {
      return i < 3 ? 'Désir sombre, niveau ' + (3 - i) : i > 3 ? 'Désir sain, niveau ' + (i - 3) : 'Désir de départ';
    },
    intro: 'Touchez un cercle voisin du départ pour y consacrer du temps.',
    message: function (s) {
      var dark = s[0] + s[1] + s[2], sain = s[4] + s[5] + s[6];
      var d = Math.round(dark * 100), h = Math.round(sain * 100);
      if (d === 0 && h > 0) return 'Les désirs sombres ont disparu. Désirs sains : ' + h + ' % de ce que la personne désire.';
      return 'Désirs sombres : ' + d + ' %. Désirs sains : ' + h + ' %.';
    }
  });
})();
