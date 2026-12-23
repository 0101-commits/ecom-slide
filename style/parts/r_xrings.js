/* xrings — 나이테 열지도: 안쪽 고리 = 첫해, 바깥 고리 = 올해, 시계 방향 열두 달, 짙을수록 큼. years[{y, v[≤12]}] 3~7, cuts[4], unit, side[{val, t}] 3 */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  ECOM.parts.xrings = function (bd, s, ctx) {
    var svg = ctx.svg(512), cx = 300, cy = 256, r0 = 62, R = 226, n = s.years.length, last = 46, st = (R - r0 - last) / (n - 1), PAL = [C.g08, C.g18, C.g40, C.g65, C.main, C.dark];
    function p(r, a) { a = (a - 90) * Math.PI / 180; return (cx + r * Math.cos(a)).toFixed(1) + ' ' + (cy + r * Math.sin(a)).toFixed(1) }
    s.years.forEach(function (Y, i) { var a = r0 + st * i, b = i === n - 1 ? R : a + st - 2, g = h.at(svg, i * 320, { 'data-fx': 'fade', 'data-ms': 420 });
      for (var m = 0; m < 12; m++) { var v = Y.v[m], t0 = m * 30 + 6 + 0.6, t1 = t0 + 28.4 - 1, d = 'M' + p(a, t0) + 'L' + p(b, t0) + 'A' + b + ' ' + b + ' 0 0 1 ' + p(b, t1) + 'L' + p(a, t1) + 'A' + a + ' ' + a + ' 0 0 0 ' + p(a, t0) + 'Z', k = 0;
        if (v == null) E('path', { d: d, fill: '#fff', stroke: C.axis, 'stroke-width': 1.5, 'stroke-dasharray': '3 4' }, g); else { s.cuts.forEach(function (c) { if (v >= c) k++ }); E('path', { d: d, fill: PAL[k], 'data-ok': 1 }, g); if (i === n - 1) { var q = p((a + b) / 2, m * 30 + 20.4).split(' '); T(g, q[0], +q[1] + 6, String(Math.round(v)), { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 800, fill: k > 3 ? '#fff' : C.ink }) } } }
      });
    for (var m = 0; m < 12; m++) { var q = p(R + 18, m * 30 + 20.4).split(' '); T(svg, q[0], +q[1] + 6, (m + 1) + (m ? '' : '월'), { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.sub }) }
    T(svg, cx, cy - 4, '안쪽 ' + s.years[0].y, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.sub }); T(svg, cx, cy + 20, '바깥 ' + s.years[n - 1].y, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 800, fill: C.main });
    var lx = 650; T(svg, lx, 24, s.unit, { 'font-size': 16, 'font-weight': 700, fill: C.ink }); PAL.forEach(function (c, i) { if (i > s.cuts.length) return; E('rect', { x: lx + i * 86, y: 38, width: 84, height: 16, fill: c, 'data-ok': 1 }, svg); if (i) T(svg, lx + i * 86, 74, String(s.cuts[i - 1]), { 'text-anchor': 'middle', 'font-size': 16, fill: C.sub }) });
    (s.side || []).slice(0, 3).forEach(function (o, i) { var g = h.at(svg, 1800 + i * 350, { 'data-fx': 'rise' }), y = 156 + i * 126; E('path', { d: 'M' + lx + ' ' + (y - 46) + 'H1168', stroke: C.axis, 'stroke-width': 1.5 }, g); T(g, lx, y, o.val, { 'font-size': 36, 'font-weight': 800, fill: i ? C.ink : C.main }); h.wrap(o.t, 18, 510).slice(0, 2).forEach(function (l, k) { T(g, lx, y + 32 + k * 25, l, { 'font-size': 18, fill: C.ink }) }) });
  };
})();
