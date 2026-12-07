/* xexplode(정식 부품) — 반투명 분리 분해도. 등각 판을 위아래로 띄워 층을 보이고, 판 사이 채움층만 반투명 초록, 수직 기둥은 판 사이 틈에서 보이는 짧은 기둥.
   왼쪽 이름표에서 한 번 꺾인 지시선. 오른쪽 = 같은 층을 옆에서 본 두 방식 비교. 판, 기둥 면은 꾸밈(data-ok, 뜻 표시 점검에서 뺌).
   dies  띄워 그릴 판 수(2~5, 없으면 4)   stackNote  쌓은 판 오른쪽 위 작은 글
   labels[{t, s, ref:['die'|'fill'|'tsv'|'base', 번호], xy[가로, 깊이], y, hi}]  이름표 4까지(ref = 가리킬 층, die 번호는 1부터, 판 수보다 크면 맨 위 판, y = 이름표 높이)
   compare[{who, how, kind:'wrap|film', s[], note}]  비교 2칸(wrap = 판 사이와 옆면을 채움, film = 판 사이에만 얇은 막) */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T, CO = Math.cos(Math.PI / 6), SI = 0.5;
  ECOM.parts.xexplode = function (bd, s, ctx) {
    var svg = ctx.svg(512), u = 27, OX = 450, OY = 318, W = 5.2, D = 5.2;
    function P(x, y, z) { return [OX + (x - y) * CO * u, OY + (x + y) * SI * u - z * u] }
    function pts(a) { return a.map(function (p) { return p[0].toFixed(1) + ',' + p[1].toFixed(1) }).join(' ') }
    function plate(g, z, hh, col, op, inset) {
      var i = inset || 0, x0 = i, y0 = i, x1 = W - i, y1 = D - i;
      var top = [P(x0, y0, z + hh), P(x1, y0, z + hh), P(x1, y1, z + hh), P(x0, y1, z + hh)];
      var left = [P(x0, y1, z + hh), P(x1, y1, z + hh), P(x1, y1, z), P(x0, y1, z)];
      var right = [P(x1, y0, z + hh), P(x1, y1, z + hh), P(x1, y1, z), P(x1, y0, z)];
      var A = { 'fill-opacity': op == null ? 1 : op, 'data-ok': 1 };
      E('polygon', Object.assign({ points: pts(left), fill: col[1] }, A), g);
      E('polygon', Object.assign({ points: pts(right), fill: col[2] }, A), g);
      E('polygon', Object.assign({ points: pts(top), fill: col[0] }, A), g);
    }
    var DR = ['#EEF1EF', C.gray, C.axis], BASE = [C.g65, C.main, C.dark], FILL = [C.g40, C.g40, C.g65];
    var TSV = [[1.3, 1.3], [2.6, 1.3], [3.9, 1.3], [1.3, 3.9], [2.6, 3.9], [3.9, 3.9]];
    var ND = Math.max(2, Math.min(5, s.dies || 4)), gap = 7 / ND, dieH = 0.3, fillH = 0.16, z = 0, Z = [], FZ = [];
    var gb = h.at(svg, 0, { 'data-fx': 'rise', 'data-ms': 420 });
    plate(gb, z, 0.4, BASE); Z.push(['base', z, 0.4]); z += 0.4 + gap;
    for (var k = 0; k < ND; k++) {
      var g = h.at(svg, 300 + k * 220, { 'data-fx': 'rise', 'data-ms': 380 });
      /* 아래 판과 이 판 사이 틈의 TSV 기둥 */
      TSV.forEach(function (p) { var a = P(p[0], p[1], z - gap + (k ? 0 : 0)), b = P(p[0], p[1], z); E('line', { x1: a[0], y1: a[1], x2: b[0], y2: b[1], stroke: C.dark, 'stroke-width': 3, 'data-ok': 1 }, g) });
      if (k) { plate(g, z - gap / 2 - fillH / 2, fillH, FILL, 0.6, 0.15); FZ.push(z - gap / 2) }
      plate(g, z, dieH, DR); Z.push(['die', z, dieH]);
      TSV.forEach(function (p) { var q = P(p[0], p[1], z + dieH); E('ellipse', { cx: q[0], cy: q[1], rx: 4, ry: 2.4, fill: C.dark, 'data-ok': 1 }, g) });
      z += dieH + gap;
    }
    /* 이름표: 왼쪽, 한 번 꺾인 지시선 */
    (s.labels || []).slice(0, 4).forEach(function (L, i) {
      var g = h.at(svg, 1700 + i * 200, { 'data-fx': 'fade', 'data-ms': 320 }), zz = L.ref[0] === 'die' ? Z[Math.min(L.ref[1], Z.length - 1)][1] + dieH / 2 : L.ref[0] === 'fill' ? FZ[Math.min(L.ref[1], FZ.length - 1)] : L.ref[0] === 'tsv' ? Z[0][2] + gap * 0.55 : 0.2, tp = P(L.xy[0], L.xy[1], zz), ly = L.y;
      E('path', { d: 'M196 ' + ly + ' H' + (tp[0] - 34) + ' L' + tp[0] + ' ' + tp[1], fill: 'none', stroke: C.sub, 'stroke-width': 1.5 }, g);
      E('circle', { cx: tp[0], cy: tp[1], r: 4, fill: C.ink }, g);
      T(g, 0, ly - 4, L.t, { 'font-size': 18, 'font-weight': 800, fill: L.hi ? C.main : C.ink });
      if (L.s) T(g, 0, ly + 20, L.s, { 'font-size': 16, fill: C.sub });
    });
    if (s.stackNote) { var gn = h.at(svg, 1500, { 'data-fx': 'fade' }), tp2 = P(W, 0, z - gap + 0.1);
      T(gn, tp2[0] + 18, tp2[1] + 6, s.stackNote, { 'font-size': 16, 'font-weight': 700, fill: C.mute }) }
    /* 오른쪽: 옆에서 본 두 방식 */
    var cmp = (s.compare || []).slice(0, 2), X0 = 790, CW = 378;
    cmp.forEach(function (q, i) {
      var y0 = 40 + i * 232, g = h.at(svg, 2400 + i * 300, { 'data-fx': 'rise', 'data-ms': 380 });
      E('rect', { x: X0, y: y0, width: CW, height: 210, rx: 10, fill: C.paper }, g);
      T(g, X0 + 20, y0 + 34, q.who, { 'font-size': 20, 'font-weight': 800, fill: C.ink });
      T(g, X0 + 20 + h.textW(q.who, 20, true) + 12, y0 + 34, q.how, { 'font-size': 18, 'font-weight': 700, fill: C.main });
      var sx = X0 + 32, sw = 150, sy = y0 + 58;
      for (var j = 0; j < 4; j++) {
        var yy = sy + j * 30;
        if (q.kind === 'wrap') { if (j < 3) E('rect', { x: sx - 10, y: yy + 14, width: sw + 20, height: 16, fill: C.g40, 'data-ok': 1 }, g) }
        else if (j < 3) E('rect', { x: sx + 4, y: yy + 16, width: sw - 8, height: 12, fill: C.cmp, 'data-ok': 1 }, g);
        E('rect', { x: sx, y: yy, width: sw, height: 14, fill: C.gray, 'data-ok': 1 }, g);
      }
      if (q.kind === 'wrap') { E('rect', { x: sx - 10, y: sy - 4, width: 10, height: 108, fill: C.g40, 'data-ok': 1 }, g); E('rect', { x: sx + sw, y: sy - 4, width: 10, height: 108, fill: C.g40, 'data-ok': 1 }, g) }
      [0.25, 0.5, 0.75].forEach(function (f) { E('line', { x1: sx + sw * f, x2: sx + sw * f, y1: sy, y2: sy + 104, stroke: C.dark, 'stroke-width': 3, 'data-ok': 1 }, g) });
      (q.s || []).forEach(function (t, k) { T(g, sx + sw + 26, sy + 34 + k * 26, t, { 'font-size': 16, fill: C.sub }) });
      T(g, X0 + 20, y0 + 192, q.note, { 'font-size': 16, 'font-weight': 700, fill: C.ink });
    });
  };
})();
