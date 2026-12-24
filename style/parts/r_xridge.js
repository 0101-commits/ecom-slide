/* xridge — 월별 능선: 달마다 하루 값이 어디에 몰렸는지 산 모양으로. 넓은 산 = 많이 출렁임, 뾰족한 산 = 잠잠함. months[{m, v[값들]}] ≤12, lo, hi, ticks[], hi_m[강조 달], side[{val, t}] 3 */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  ECOM.parts.xridge = function (bd, s, ctx) {
    var svg = ctx.svg(512), x0 = 56, x1 = 690, y0 = 74, st = 35, bw = s.bw || 7; function X(v) { return x0 + (x1 - x0) * (v - s.lo) / (s.hi - s.lo) }
    s.ticks.forEach(function (v) { E('path', { d: 'M' + X(v) + ' 36V' + (y0 + 11 * st + 4), stroke: C.axis, 'stroke-width': 1.5, 'stroke-dasharray': '3 5' }, svg); T(svg, X(v), 500, String(v), { 'text-anchor': 'middle', 'font-size': 16, fill: C.sub }) });
    var K = s.months.map(function (M) { var a = []; for (var i = 0; i <= 160; i++) { var x = s.lo + (s.hi - s.lo) * i / 160, d = 0; M.v.forEach(function (v) { d += Math.exp(-0.5 * Math.pow((x - v) / bw, 2)) }); a.push(d / M.v.length) } return a }), mx = Math.max.apply(null, K.map(function (a) { return Math.max.apply(null, a) }));
    s.months.forEach(function (M, i) { var y = y0 + i * st, g = h.at(svg, i * 170, { 'data-fx': 'rise', 'data-ms': 360 }), hi = (s.hi_m || []).indexOf(M.m) >= 0, d = 'M' + x0 + ' ' + y; K[i].forEach(function (k, j) { d += 'L' + (x0 + (x1 - x0) * j / 160).toFixed(1) + ' ' + (y - 66 * Math.pow(k / mx, 0.8)).toFixed(1) }); E('path', { d: d + 'L' + x1 + ' ' + y + 'Z', fill: hi ? C.main : C.g40, 'fill-opacity': 0.86, stroke: '#fff', 'stroke-width': 1.5, 'data-ok': 1 }, g);
      T(g, 0, y, M.m + '월', { 'font-size': 16, 'font-weight': hi ? 800 : 500, fill: hi ? C.main : C.ink }); var a = M.v.reduce(function (p, q) { return p + q }, 0) / M.v.length; E('circle', { cx: X(a), cy: y, r: 4, fill: C.dark, stroke: '#fff', 'stroke-width': 1.5 }, g); T(g, 706, y, Math.round(a).toLocaleString(), { 'font-size': 16, 'font-weight': 700, fill: hi ? C.main : C.sub }) });
    T(svg, 706, 34, '월평균', { 'font-size': 16, 'font-weight': 700, fill: C.sub });
    var lx = 810; (s.side || []).slice(0, 3).forEach(function (o, i) { var g = h.at(svg, 1800 + i * 350, { 'data-fx': 'rise' }), y = 92 + i * 146; E('path', { d: 'M' + lx + ' ' + (y - 48) + 'H1168', stroke: C.axis, 'stroke-width': 1.5 }, g); T(g, lx, y, o.val, { 'font-size': 36, 'font-weight': 800, fill: i ? C.ink : C.main }); h.wrap(o.t, 18, 356).slice(0, 3).forEach(function (l, k) { T(g, lx, y + 32 + k * 25, l, { 'font-size': 18, fill: C.ink }) }) });
  };
})();
