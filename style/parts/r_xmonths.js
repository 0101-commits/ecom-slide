/* xmonths — 달별 칸 안의 일별 값: 달마다 칸 하나, 하루 점 하나, 칸 안 띠 = 그달 최저~최고, 굵은 선 = 월평균. days[[날짜, 값]], lo, hi, ticks[], picks[{d, val, t, up}] , side[{val, t}] 3 */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  ECOM.parts.xmonths = function (bd, s, ctx) {
    var svg = ctx.svg(512), x0 = 52, W = 780, cw = W / 12, y1 = 462, H = 430, sx = 870, Y = function (v) { return y1 - (v - s.lo) / (s.hi - s.lo) * H }, M = {}, pos = {};
    s.days.forEach(function (d) { var m = +d[0].slice(5, 7); (M[m] = M[m] || []).push(d) });
    s.ticks.forEach(function (v) { E('path', { d: 'M' + x0 + ' ' + Y(v) + 'H' + (x0 + W), stroke: C.axis, 'stroke-width': 1.5, 'stroke-dasharray': '2 5' }, svg); T(svg, x0 - 10, Y(v) + 6, v.toLocaleString(), { 'text-anchor': 'end', 'font-size': 16, fill: C.mute }) });
    var prev = null;
    for (var m = 1; m <= 12; m++) { var a = M[m] || [], x = x0 + (m - 1) * cw, g = h.at(svg, m * 130, { 'data-fx': 'fade', 'data-ms': 300 }); T(g, x + cw / 2, 498, m + '월', { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.sub }); if (!a.length) continue;
      var v = a.map(function (d) { return d[1] }), mx = Math.max.apply(0, v), mn = Math.min.apply(0, v), av = v.reduce(function (p, q) { return p + q }, 0) / v.length, up = prev == null || av >= prev;
      E('rect', { x: x + 4, y: Y(mx) - 6, width: cw - 8, height: Y(mn) - Y(mx) + 12, rx: 8, fill: up ? C.g18 : '#F3E2D6', 'data-ok': 1 }, g);
      a.forEach(function (d) { var px = x + 9 + (+d[0].slice(8) - 1) / 30 * (cw - 18), py = Y(d[1]); pos[d[0]] = [px, py]; E('circle', { cx: px, cy: py, r: 2.6, fill: up ? C.main : C.warn, 'data-ok': 1 }, g) });
      E('path', { d: 'M' + (x + 4) + ' ' + Y(av) + 'H' + (x + cw - 4), stroke: up ? C.dark : C.warn, 'stroke-width': 3.5 }, g); prev = av }
    (s.picks || []).forEach(function (o, i) { var q = pos[o.d], g = h.at(svg, 1900 + i * 300, { 'data-fx': 'fade' }); E('circle', { cx: q[0], cy: q[1], r: 6, fill: '#fff', stroke: C.ink, 'stroke-width': 2.5 }, g); T(g, q[0] + (o.dx || 0), q[1] + (o.dy || -18), o.val, { 'text-anchor': o.a || 'middle', 'font-size': 20, 'font-weight': 800, fill: C.ink }); });
    [[C.g18, C.main, '월평균이 전월보다 오름'], ['#F3E2D6', C.warn, '월평균이 전월보다 내림']].forEach(function (l, i) { E('rect', { x: sx, y: 4 + i * 26, width: 26, height: 18, rx: 5, fill: l[0], 'data-ok': 1 }, svg); E('circle', { cx: sx + 13, cy: 13 + i * 26, r: 3.5, fill: l[1], 'data-ok': 1 }, svg); T(svg, sx + 36, 19 + i * 26, l[2], { 'font-size': 16, fill: C.sub }) });
    (s.side || []).slice(0, 3).forEach(function (o, i) { var g = h.at(svg, 2200 + i * 350, { 'data-fx': 'rise' }), y = 126 + i * 134; E('path', { d: 'M' + sx + ' ' + (y - 46) + 'H1168', stroke: C.axis, 'stroke-width': 1.5 }, g); T(g, sx, y, o.val, { 'font-size': 34, 'font-weight': 800, fill: i ? C.ink : C.main }); h.wrap(o.t, 18, 1168 - sx).slice(0, 3).forEach(function (l, k) { T(g, sx, y + 30 + k * 25, l, { 'font-size': 18, fill: C.ink }) }) });
  };
})();
