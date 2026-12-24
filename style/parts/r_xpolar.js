/* xpolar — 원형 달 차트: 12달을 시계처럼 놓고 바깥으로 뻗은 막대 = 값. a[12] 지난해(연한), b[≤12] 올해(진한), names[2], max, rings[], side[{val, t}] 3, hi 강조 달 */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  ECOM.parts.xpolar = function (bd, s, ctx) {
    var svg = ctx.svg(512), cx = 330, cy = 258, r0 = 74, R = 212, mx = s.max; function P(m, r, off) { var a = (m * 30 - 90 + (off || 0)) * Math.PI / 180; return [cx + r * Math.cos(a), cy + r * Math.sin(a)] } function L(v) { return r0 + (R - r0) * v / mx }
    (s.rings || []).forEach(function (v) { E('circle', { cx: cx, cy: cy, r: L(v), fill: 'none', stroke: C.axis, 'stroke-width': 1.5, 'stroke-dasharray': '3 5' }, svg) });
    function bar(m, v, off, w, col, g) { var p = P(m, r0, off), q = P(m, L(v), off); E('path', { d: 'M' + p + 'L' + q, stroke: col, 'stroke-width': w, 'stroke-linecap': 'round' }, g) }
    (s.a || []).forEach(function (v, m) { bar(m, v, -6, 8, C.g40, h.at(svg, m * 50, { 'data-fx': 'fade' })) });
    (s.b || []).forEach(function (v, m) { var g = h.at(svg, 800 + m * 110, { 'data-fx': 'fade' }); bar(m, v, 5, 14, C.main, g); if ((s.hi || []).indexOf(m) >= 0) { var p = P(m, L(v) + 26, 9); T(g, p[0], p[1] + 6, String(Math.round(v)), { 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 800, fill: C.main }) } });
    for (var m = 0; m < 12; m++) { var p = P(m, r0 - 16); T(svg, p[0], p[1] + 6, String(m + 1), { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.sub }) }
    T(svg, cx, cy + 6, '월', { 'text-anchor': 'middle', 'font-size': 16, fill: C.mute });
    (s.rings || []).forEach(function (v, i) { var p = P(9.5, L(v)), t = String(v); E('rect', { x: p[0] - 20, y: p[1] - 12, width: 40, height: 22, fill: '#fff' }, svg); T(svg, p[0], p[1] + 5, t, { 'text-anchor': 'middle', 'font-size': 16, fill: C.mute }) });
    (s.names || []).forEach(function (t, i) { E('rect', { x: 690 + i * 150, y: 26, width: 22, height: i ? 14 : 8, rx: 4, fill: i ? C.main : C.g40, 'data-ok': 1 }, svg); T(svg, 722 + i * 150, 39, t, { 'font-size': 16, 'font-weight': 700, fill: C.ink }) });
    (s.side || []).slice(0, 3).forEach(function (o, i) { var g = h.at(svg, 1800 + i * 350, { 'data-fx': 'rise' }), y = 120 + i * 134; E('path', { d: 'M690 ' + (y - 48) + 'H1168', stroke: C.axis, 'stroke-width': 1.5 }, g); T(g, 690, y, o.val, { 'font-size': 36, 'font-weight': 800, fill: i ? C.ink : C.main }); h.wrap(o.t, 18, 470).forEach(function (l, k) { T(g, 690, y + 32 + k * 25, l, { 'font-size': 18, fill: C.ink }) }) });
  };
})();
