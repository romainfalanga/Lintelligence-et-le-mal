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
    var btnReset = document.getElementById('reseau-reset');
    if (!svg) return;

    var W = 520, H = 340, N = 6, MAX_IDEAS = 24;
    var FALSE_IDX = [1, 4];
    var base = [];
    for (var i = 0; i < N; i++) {
      var a = -Math.PI / 2 + (i * 2 * Math.PI) / N;
      base.push({ x: W / 2 + 215 * Math.cos(a), y: H / 2 + 135 * Math.sin(a), parents: null, gen: 0 });
    }

    var nodes, pairs, selected, lastNew, note;

    function reset() {
      nodes = base.slice(); pairs = {}; selected = -1; lastNew = -1; note = '';
      render();
    }

    function isFalse(i, memo) {
      if (memo[i] !== undefined) return memo[i];
      var n = nodes[i];
      memo[i] = n.parents
        ? isFalse(n.parents[0], memo) || isFalse(n.parents[1], memo)
        : FALSE_IDX.indexOf(i) !== -1;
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
    }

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
    if (!svg) return;

    var X0 = 22, X1 = 498, Y0 = 232, Y1 = 16, START = 50;
    var self, env, lag, joy, acts;

    function reset() { self = [START]; env = [START]; lag = START; joy = 0; acts = []; render(); }

    // Le plaisir immédiat s'estompe vite ; l'état de l'environnement finit par se répercuter sur soi.
    // Aucune borne : on peut toujours faire mieux, ou pire.
    function act(kind) {
      var e = env[env.length - 1];
      if (kind === 'moi') { joy = joy * 0.5 + 26; e -= 10; } else { joy = joy * 0.5 + 4; e += 6; }
      lag += 0.4 * (e - lag);
      self.push(1.2 * lag - 10 + joy); env.push(e); acts.push(kind);
      render();
    }

    function render() {
      svg.innerHTML = '';
      var n = acts.length, s = self[n], e = env[n];

      // Les échelles s'adaptent : la courbe ne touche jamais le bord du schéma.
      var all = self.concat(env);
      var hi = Math.max(100, Math.max.apply(null, all)), lo = Math.min(0, Math.min.apply(null, all));
      var pad = (hi - lo) * 0.08; hi += pad; if (lo < 0) lo -= pad;
      var span = Math.max(12, n);
      function x(i) { return X0 + (i * (X1 - X0)) / span; }
      function y(v) { return Y0 - ((v - lo) / (hi - lo)) * (Y0 - Y1); }
      function path(arr) {
        return arr.map(function (v, i) { return (i ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(v).toFixed(1); }).join(' ');
      }

      el('line', { x1: X0, y1: Y0, x2: X1, y2: Y0, 'class': 'axis' }, svg);
      el('line', { x1: X0, y1: y(START), x2: X1, y2: y(START), 'class': 'grid' }, svg);
      if (n) el('path', { d: path(self) + ' L' + x(n) + ' ' + Y0 + ' L' + x(0) + ' ' + Y0 + ' Z', 'class': 'area' }, svg);
      el('path', { d: path(env), 'class': 'curve env' }, svg);
      el('path', { d: path(self), 'class': 'curve self' }, svg);
      var small = n > 30;
      self.forEach(function (v, i) {
        if (small && i !== n) return;
        var cls = i === 0 ? 'pt' : 'pt ' + (acts[i - 1] === 'moi' ? 'bad' : 'good');
        el('circle', { cx: x(i), cy: y(v), r: i === n ? 8 : 5.5, 'class': cls }, svg);
      });

      var msg;
      if (!n) {
        msg = 'Au départ, votre bien-être et l\u2019harmonie de votre environnement sont au même niveau.';
      } else {
        var d = Math.round(s) - START, de = Math.round(e) - START;
        var haut = d > 0 ? 'plus haut qu\u2019au départ' : d < 0 ? 'plus bas qu\u2019au départ' : 'au niveau de départ';
        var harm = de > 0 ? 'plus haute qu\u2019au départ' : de < 0 ? 'plus basse qu\u2019au départ' : 'au niveau de départ';
        msg = 'Étape ' + n + '. Votre bien-être est ' + haut + '. L\u2019harmonie de votre environnement est ' + harm + '.';
      }
      status.textContent = msg;
    }

    bMoi.addEventListener('click', function () { act('moi'); });
    bTous.addEventListener('click', function () { act('tous'); });
    bReset.addEventListener('click', reset);
    reset();
  })();
})();
