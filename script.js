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

  function rng(seed) {
    return function () { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
  }

  function onActivate(node, fn) {
    node.addEventListener('click', fn);
    node.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); fn(); }
    });
  }

  // ───────── Partie 1 : relier des variables, puis les idées qui en naissent ─────────
  (function () {
    var svg = svgOf('fig-reseau');
    var status = document.getElementById('reseau-status');
    var btnFaux = document.getElementById('reseau-faux');
    var btnReset = document.getElementById('reseau-reset');
    if (!svg) return;

    var W = 520, H = 340, N = 6, MAX_IDEAS = 24;
    var FALSE_IDX = [1, 4];
    var base = [];
    for (var i = 0; i < N; i++) {
      var a = -Math.PI / 2 + (i * 2 * Math.PI) / N;
      base.push({ x: W / 2 + 215 * Math.cos(a), y: H / 2 + 135 * Math.sin(a), parents: null, gen: 0 });
    }

    var nodes, pairs, selected, withFalse, lastNew, note;

    function reset() {
      nodes = base.slice(); pairs = {}; selected = -1; withFalse = false; lastNew = -1; note = '';
      render();
    }

    function isFalse(i, memo) {
      if (memo[i] !== undefined) return memo[i];
      var n = nodes[i];
      memo[i] = n.parents
        ? isFalse(n.parents[0], memo) || isFalse(n.parents[1], memo)
        : withFalse && FALSE_IDX.indexOf(i) !== -1;
      return memo[i];
    }

    function place(p, q) {
      var mx = (p.x + q.x) / 2, my = (p.y + q.y) / 2;
      var dx = q.x - p.x, dy = q.y - p.y, len = Math.sqrt(dx * dx + dy * dy) || 1;
      var nx = -dy / len, ny = dx / len;
      var offsets = [0, 28, -28, 56, -56, 84, -84, 112, -112];
      for (var k = 0; k < offsets.length; k++) {
        var x = mx + nx * offsets[k], y = my + ny * offsets[k];
        if (x < 18 || x > W - 18 || y < 18 || y > H - 18) continue;
        var free = nodes.every(function (n) {
          var ddx = n.x - x, ddy = n.y - y;
          return ddx * ddx + ddy * ddy >= 30 * 30;
        });
        if (free) return { x: x, y: y };
      }
      return { x: mx, y: my };
    }

    function pick(i) {
      note = '';
      if (selected === -1) { selected = i; lastNew = -1; }
      else if (selected === i) { selected = -1; }
      else {
        var a = Math.min(selected, i), b = Math.max(selected, i), key = a + '-' + b;
        if (pairs[key]) note = 'Ces deux éléments sont déjà reliés. ';
        else if (nodes.length - N >= MAX_IDEAS) note = 'Le schéma est plein. Touchez « Recommencer » pour repartir de zéro. ';
        else {
          var pos = place(nodes[a], nodes[b]);
          nodes.push({ x: pos.x, y: pos.y, parents: [a, b], gen: 1 + Math.max(nodes[a].gen, nodes[b].gen) });
          pairs[key] = true;
          lastNew = nodes.length - 1;
        }
        selected = -1;
      }
      render();
    }

    function render() {
      svg.innerHTML = '';
      var memo = {};
      var gLinks = el('g', {}, svg), gNodes = el('g', {}, svg), gHits = el('g', {}, svg);
      var ideas = 0, deep = 0, wrong = 0;

      nodes.forEach(function (n, i) {
        var bad = isFalse(i, memo);
        if (n.parents) {
          ideas++; if (n.gen > 1) deep++; if (bad) wrong++;
          n.parents.forEach(function (pi) {
            el('line', { x1: nodes[pi].x, y1: nodes[pi].y, x2: n.x, y2: n.y, 'class': 'link' + (bad ? ' bad' : '') }, gLinks);
          });
        }
        var cls = (n.parents ? 'idea' : 'var') + (bad ? ' bad' : '') + (selected === i ? ' sel' : '') + (lastNew === i ? ' new' : '');
        el('circle', { cx: n.x, cy: n.y, r: n.parents ? 11 : 17, 'class': cls }, gNodes);
        if (selected === i) el('circle', { cx: n.x, cy: n.y, r: (n.parents ? 11 : 17) + 7, 'class': 'ring' }, gNodes);
        var hit = el('circle', {
          cx: n.x, cy: n.y, r: n.parents ? 22 : 36, 'class': 'hit', tabindex: 0, role: 'button',
          'aria-label': n.parents ? 'Idée ' + (i - N + 1) : 'Variable ' + (i + 1)
        }, gHits);
        onActivate(hit, function () { pick(i); });
      });

      var msg;
      if (!ideas) {
        msg = selected === -1 ? 'Touchez une variable, puis une autre, pour les relier.' : 'Touchez maintenant une deuxième variable.';
      } else {
        msg = plural(ideas, 'idée nouvelle', 'idées nouvelles');
        if (deep) msg += ', dont ' + deep + (deep > 1 ? ' nées' : ' née') + ' d’une autre idée';
        msg += '. ';
        msg += wrong ? (wrong === ideas ? (ideas > 1 ? 'Toutes sont fausses.' : 'Elle est fausse.') : plural(wrong, 'est fausse.', 'sont fausses.'))
                     : (ideas > 1 ? 'Toutes sont justes.' : 'Elle est juste.');
        if (ideas === 1 && selected === -1) msg += ' Essayez de relier cette idée à une variable.';
      }
      status.textContent = note + msg;
      btnFaux.textContent = withFalse ? 'Rendre toutes les variables justes' : 'Rendre deux variables fausses';
    }

    btnFaux.addEventListener('click', function () { withFalse = !withFalse; lastNew = -1; note = ''; render(); });
    btnReset.addEventListener('click', reset);
    reset();
  })();

  // ───────── Partie 2 : plus on voit large, plus on peut dans les deux sens ─────────
  (function () {
    var svg = svgOf('fig-portee');
    var input = document.getElementById('largeur');
    var outBien = document.getElementById('portee-bien');
    var outMal = document.getElementById('portee-mal');
    if (!svg || !input) return;

    var cx = 260, cy = 150, RMAX = 140;
    var rand = rng(11);
    var pts = [];
    var guard = 0;
    while (pts.length < 36 && guard++ < 5000) {
      var r = 20 + (RMAX - 24) * Math.sqrt(rand());
      var a = Math.PI * (0.04 + 0.92 * rand());
      var p = { x: r * Math.cos(a), y: r * Math.sin(a), d: r };
      if (p.y < 11) continue;
      var ok = pts.every(function (q) { var dx = q.x - p.x, dy = q.y - p.y; return dx * dx + dy * dy > 17 * 17; });
      if (ok) pts.push(p);
    }

    [50, 95, RMAX].forEach(function (r) { el('circle', { cx: cx, cy: cy, r: r, 'class': 'guide' }, svg); });
    var halfBien = el('path', { 'class': 'half bien' }, svg);
    var halfMal = el('path', { 'class': 'half mal' }, svg);
    el('line', { x1: 20, y1: cy, x2: 500, y2: cy, 'class': 'axis' }, svg);
    var dots = [];
    pts.forEach(function (p) {
      dots.push({ d: p.d, up: el('circle', { cx: cx + p.x, cy: cy - p.y, r: 5.5 }, svg), down: el('circle', { cx: cx + p.x, cy: cy + p.y, r: 5.5 }, svg) });
    });
    el('circle', { cx: cx, cy: cy, r: 7, 'class': 'me' }, svg);

    function render() {
      var r = 14 + (Number(input.value) / 100) * (RMAX - 14);
      var x0 = cx - r, x1 = cx + r;
      halfBien.setAttribute('d', 'M' + x0 + ' ' + cy + ' A' + r + ' ' + r + ' 0 0 1 ' + x1 + ' ' + cy + ' Z');
      halfMal.setAttribute('d', 'M' + x0 + ' ' + cy + ' A' + r + ' ' + r + ' 0 0 0 ' + x1 + ' ' + cy + ' Z');
      var n = 0;
      dots.forEach(function (d) {
        var on = d.d <= r - 3;
        if (on) n++;
        d.up.setAttribute('class', 'spot' + (on ? ' on bien' : ''));
        d.down.setAttribute('class', 'spot' + (on ? ' on mal' : ''));
      });
      outBien.textContent = n;
      outMal.textContent = n;
    }
    input.addEventListener('input', render);
    render();
  })();

  // ───────── Partie 3 : agir pour soi seul ou en tenant compte des autres ─────────
  (function () {
    var svg = svgOf('fig-choix');
    var status = document.getElementById('choix-status');
    var bMoi = document.getElementById('choix-moi');
    var bTous = document.getElementById('choix-tous');
    var bReset = document.getElementById('choix-reset');
    var ghostLegend = document.getElementById('choix-ghost');
    if (!svg) return;

    var MAX = 12, X0 = 22, X1 = 498, Y0 = 388, Y1 = 196;
    var SC = { x: 260, y: 82 };
    var ORDER = [3, 8, 0, 6, 1, 9, 4, 7, 2, 5];
    var neighbours = [];
    [-64, -32, 0, 32, 64].forEach(function (deg) {
      var a = (deg * Math.PI) / 180;
      neighbours.push({ x: SC.x + 205 * Math.cos(a), y: SC.y + 66 * Math.sin(a) });
      neighbours.push({ x: SC.x - 205 * Math.cos(a), y: SC.y + 66 * Math.sin(a) });
    });

    var self, env, lag, joy, acts, ghost = null;

    function clamp(v) { return Math.max(0, Math.min(100, v)); }
    function x(i) { return X0 + (i * (X1 - X0)) / MAX; }
    function y(v) { return Y0 - (v / 100) * (Y0 - Y1); }

    function start() { self = [50]; env = [50]; lag = 50; joy = 0; acts = []; render(); }

    function reset() {
      if (acts.length) ghost = self.slice();
      start();
    }

    // Le plaisir immédiat s'estompe vite ; l'état de l'environnement finit par se répercuter sur soi.
    function act(kind) {
      if (acts.length >= MAX) return;
      var e = env[env.length - 1];
      if (kind === 'moi') { joy = joy * 0.5 + 26; e -= 10; } else { joy = joy * 0.5 + 4; e += 6; }
      e = clamp(e);
      lag += 0.4 * (e - lag);
      self.push(clamp(1.2 * lag - 10 + joy)); env.push(e); acts.push(kind);
      render();
    }

    function path(arr) {
      return arr.map(function (v, i) { return (i ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(v).toFixed(1); }).join(' ');
    }

    function render() {
      svg.innerHTML = '';
      var n = acts.length, s = self[n], e = env[n];

      // La scène : moi au centre, mon environnement autour
      var healthy = Math.round(e / 10);
      neighbours.forEach(function (p, i) {
        el('line', { x1: SC.x, y1: SC.y, x2: p.x, y2: p.y, 'class': 'tie' }, svg);
      });
      neighbours.forEach(function (p, i) {
        var good = ORDER.indexOf(i) < healthy;
        el('circle', { cx: p.x, cy: p.y, r: 12, 'class': 'other' + (good ? '' : ' bad') }, svg);
      });
      el('circle', { cx: SC.x, cy: SC.y, r: (12 + s * 0.3).toFixed(1), 'class': 'self-dot' }, svg);

      // Le graphique
      el('line', { x1: X0, y1: Y0, x2: X1, y2: Y0, 'class': 'axis' }, svg);
      el('line', { x1: X0, y1: y(50), x2: X1, y2: y(50), 'class': 'grid' }, svg);
      for (var i = 1; i <= MAX; i++) el('line', { x1: x(i), y1: Y0, x2: x(i), y2: Y0 + 5, 'class': 'axis' }, svg);
      if (ghost) el('path', { d: path(ghost), 'class': 'curve ghost' }, svg);
      if (n) el('path', { d: path(self) + ' L' + x(n) + ' ' + Y0 + ' L' + x(0) + ' ' + Y0 + ' Z', 'class': 'area' }, svg);
      el('path', { d: path(env), 'class': 'curve env' }, svg);
      el('path', { d: path(self), 'class': 'curve self' }, svg);
      self.forEach(function (v, i) {
        var cls = i === 0 ? 'pt' : 'pt ' + (acts[i - 1] === 'moi' ? 'bad' : 'good');
        el('circle', { cx: x(i), cy: y(v), r: i === n ? 8 : 5.5, 'class': cls }, svg);
      });

      var msg;
      if (!n) {
        msg = ghost ? 'Nouvel essai. La courbe grise rappelle votre bien-être à l’essai précédent.'
                    : 'Au départ, votre bien-être et l’harmonie de votre environnement sont au même niveau.';
      } else {
        var d = Math.round(s) - 50;
        msg = 'Étape ' + n + ' sur ' + MAX + '. Votre bien-être est ' +
          (d > 0 ? 'plus haut qu’au départ' : d < 0 ? 'plus bas qu’au départ' : 'au même niveau qu’au départ') +
          ' (' + (d > 0 ? '+' : '') + d + '). ' + healthy + ' de vos 10 proches vont bien.';
        if (n >= MAX) msg += ' Fin de l’essai : touchez « Recommencer » pour comparer avec l’autre manière d’agir.';
      }
      status.textContent = msg;
      bMoi.disabled = bTous.disabled = n >= MAX;
      ghostLegend.hidden = !ghost;
    }

    bMoi.addEventListener('click', function () { act('moi'); });
    bTous.addEventListener('click', function () { act('tous'); });
    bReset.addEventListener('click', reset);
    start();
  })();

  // ───────── Partie 4 : le risque de souffrir et la propagation dans une société ─────────
  (function () {
    var svg = svgOf('fig-societe');
    var status = document.getElementById('societe-status');
    var input = document.getElementById('risque');
    var bReset = document.getElementById('societe-reset');
    var barBien = document.getElementById('bar-bien');
    var barMal = document.getElementById('bar-mal');
    if (!svg || !input) return;

    var SIDE = 10, STEP = 32;
    var rand = rng(23);
    var people = [];
    for (var row = 0; row < SIDE; row++) {
      for (var col = 0; col < SIDE; col++) {
        people.push({
          row: row, col: col, selfish: false,
          resist: 0.1 + 0.9 * rand(),
          node: el('circle', { cx: 16 + col * STEP, cy: 16 + row * STEP, r: 12, 'class': 'person' }, svg)
        });
      }
    }
    var timer = null, moved = false;

    function at(r, c) { return r < 0 || c < 0 || r >= SIDE || c >= SIDE ? null : people[r * SIDE + c]; }

    function pressure(p, base) {
      var total = 0, bad = 0;
      for (var dr = -1; dr <= 1; dr++) for (var dc = -1; dc <= 1; dc++) {
        if (!dr && !dc) continue;
        var q = at(p.row + dr, p.col + dc);
        if (q) { total++; if (q.selfish) bad++; }
      }
      return base * (0.55 + 0.45 * (bad / total));   // l'entourage amplifie le risque
    }

    function tick() {
      var base = Number(input.value) / 100;
      var next = people.map(function (p) {
        var pr = pressure(p, base);
        if (!p.selfish) return pr > p.resist;
        return !(pr < 0.05 || pr < p.resist - 0.12);   // on revient moins facilement qu'on ne bascule
      });
      var changed = false;
      people.forEach(function (p, i) { if (p.selfish !== next[i]) { p.selfish = next[i]; changed = true; } });
      render();
      if (!changed) { clearInterval(timer); timer = null; }
    }

    function run() { moved = true; if (!timer) timer = setInterval(tick, 320); }

    function render() {
      var bad = 0;
      people.forEach(function (p) {
        if (p.selfish) bad++;
        p.node.setAttribute('class', 'person' + (p.selfish ? ' bad' : ''));
      });
      var good = people.length - bad;
      barBien.style.width = good + '%';
      barMal.style.width = bad + '%';
      barBien.textContent = good >= 12 ? good : '';
      barMal.textContent = bad >= 12 ? bad : '';
      if (!bad) {
        status.textContent = moved
          ? 'Les 100 personnes ont une intelligence harmonieuse.'
          : 'Au départ, les 100 personnes ont une intelligence harmonieuse. Augmentez le risque.';
      } else if (!good) {
        status.textContent = 'Les 100 personnes pensent d’abord à elles.';
      } else {
        status.textContent = plural(good, 'personne garde', 'personnes gardent') + ' une intelligence harmonieuse. ' +
          plural(bad, 'pense', 'pensent') + ' d’abord à ' + (bad > 1 ? 'elles' : 'elle') + '.';
      }
    }

    input.addEventListener('input', run);
    bReset.addEventListener('click', function () {
      if (timer) { clearInterval(timer); timer = null; }
      people.forEach(function (p) { p.selfish = false; });
      input.value = 0; moved = false; render();
    });
    render();
  })();
})();
