/* xgrid — 여러 해 달 칸: 가로 = 해, 세로 = 달, 칸 하나 = 한 달. 색 = 값 구간. from(첫 해), v[달마다 값, 첫 해 1월부터, 없으면 null], cuts[] 5, cols[] 6, unit, marks[{y, m, t}] 테두리 칸과 위쪽 이름, side[{val, t}] 3(아래 가로) */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  ECOM.parts.xgrid = function (bd, s, ctx) {
    var svg = ctx.svg(512), n = Math.ceil(s.v.length / 12), x0 = 44, cw = (1168 - x0) / n, rh = 24, y0 = 62, PAL = [C.dark, C.main, C.g65, C.g40, C.g18, '#D9B49A', C.warn], col = function (v) { var k = 0; s.cuts.forEach(function (c) { if (v >= c) k++ }); return PAL[k] };
    for (var m = 0; m < 12; m += 1) if (m % 2 === 0) T(svg, 0, y0 + m * rh + 18, (m + 1) + '월', { 'font-size': 16, fill: C.mute });
    for (var i = 0; i < n; i++) { var g = h.at(svg, i * 45, { 'data-fx': 'fade', 'data-ms': 240 }), y = s.from + i; if (y % 5 === 0) T(g, x0 + i * cw + cw / 2, y0 + 12 * rh + 22, String(y), { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.sub });
      for (m = 0; m < 12; m++) { var v = s.v[i * 12 + m]; if (v != null) E('rect', { x: x0 + i * cw + 1, y: y0 + m * rh + 1, width: cw - 2, height: rh - 2, rx: 3, fill: col(v), 'data-ok': 1 }, g) } }
    (s.marks || []).forEach(function (o, k) { var i = o.y - s.from, X = x0 + i * cw, g = h.at(svg, 2100 + k * 250, { 'data-fx': 'fade' }); E('rect', { x: X, y: y0 + (o.m - 1) * rh, width: cw, height: rh, rx: 4, fill: 'none', stroke: C.ink, 'stroke-width': 3 }, g); E('path', { d: 'M' + (X + cw / 2) + ' ' + (y0 + (o.m - 1) * rh) + 'V' + (y0 - 8), stroke: C.ink, 'stroke-width': 1.5 }, g); T(g, X + cw / 2 + (o.dx || 0), y0 - 36, o.val, { 'text-anchor': o.a || 'middle', 'font-size': 18, 'font-weight': 800, fill: C.ink }); T(g, X + cw / 2 + (o.dx || 0), y0 - 14, o.t, { 'text-anchor': o.a || 'middle', 'font-size': 16, fill: C.sub }) });
    var ly = 392 - 14; (s.leg || []).forEach(function (t, k) { var X = x0 + k * 112; E('rect', { x: X, y: ly + 1, width: 18, height: 14, rx: 3, fill: PAL[k], 'data-ok': 1 }, svg); T(svg, X + 24, ly + 14, t, { 'font-size': 16, fill: C.sub }) }); T(svg, 1168, ly + 14, s.unit, { 'text-anchor': 'end', 'font-size': 16, 'font-weight': 700, fill: C.sub });
    (s.side || []).slice(0, 3).forEach(function (o, k) { var X = k * 400, g = h.at(svg, 2600 + k * 300, { 'data-fx': 'rise' }); E('path', { d: 'M' + X + ' 412H' + (X + 368), stroke: C.axis, 'stroke-width': 1.5 }, g); T(g, X, 448, o.val, { 'font-size': 28, 'font-weight': 800, fill: k ? C.ink : C.main }); h.wrap(o.t, 17, 368).slice(0, 2).forEach(function (l, q) { T(g, X, 474 + q * 23, l, { 'font-size': 17, fill: C.ink }) }) });
  };
})();
