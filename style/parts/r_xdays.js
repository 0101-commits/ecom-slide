/* xdays — 일별 달력: 달마다 한 줄, 하루 한 칸. 색 = 앞 거래일 대비 변화(오름 초록, 내림 갈색). days[["2026-01-02", 변화율]], unit, picks[{d, t, val}] 3까지, cut[2] 색 경계, legend[4] */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  ECOM.parts.xdays = function (bd, s, ctx) {
    var svg = ctx.svg(512), M = {}, c = s.cut || [0.3, 0.8], cw = 25, rh = 36, x0 = 64, y0 = 44, pos = {};
    (s.days || []).forEach(function (d) { var m = +d[0].slice(5, 7); (M[m] = M[m] || {})[+d[0].slice(8)] = d[1] });
    function col(v) { var a = Math.abs(v); return v >= 0 ? (a >= c[1] ? C.main : a >= c[0] ? C.g40 : C.g08) : (a >= c[1] ? C.warn : a >= c[0] ? '#D9B49A' : '#F6EDE6') }
    [1, 5, 10, 15, 20, 25, 31].forEach(function (d) { T(svg, x0 + (d - 0.5) * cw, 28, String(d), { 'text-anchor': 'middle', 'font-size': 16, fill: C.mute }) });
    for (var m = 1; m <= 12; m++) {
      var y = y0 + (m - 1) * rh, g = h.at(svg, m * 90, { 'data-fx': 'fade', 'data-ms': 260 }); T(g, 0, y + 22, m + '월', { 'font-size': 16, 'font-weight': 700, fill: C.ink });
      for (var d = 1; d <= 31; d++) { var v = (M[m] || {})[d], X = x0 + (d - 1) * cw;
        if (v == null) { if (new Date(2026, m - 1, d).getMonth() === m - 1) E('circle', { cx: X + cw / 2, cy: y + 16, r: 1.5, fill: C.axis }, g) }
        else { E('rect', { x: X + 1, y: y + 1, width: cw - 3, height: 29, rx: 3, fill: col(v), 'data-ok': 1 }, g); pos[m + '-' + d] = [X + 1, y + 1] } }
    }
    var px = 878;
    (s.picks || []).slice(0, 3).forEach(function (p, i) { var a = p.d.split('-'), q = pos[(+a[1]) + '-' + (+a[2])], y = 78 + i * 116, g = h.at(svg, 1500 + i * 400, { 'data-fx': 'fade' });
      if (q) { E('rect', { x: q[0] - 1.5, y: q[1] - 1.5, width: cw, height: 32, rx: 4, fill: 'none', stroke: C.ink, 'stroke-width': 3 }, g); E('rect', { x: px, y: y - 21, width: 23, height: 26, rx: 4, fill: p.up ? C.main : C.warn, stroke: C.ink, 'stroke-width': 3, 'data-ok': 1 }, g) }
      T(g, px + 36, y, p.val, { 'font-size': 26, 'font-weight': 800, fill: p.up ? C.main : C.warn }); h.wrap(p.t, 16, 280).forEach(function (l, k) { T(g, px, y + 28 + k * 23, l, { 'font-size': 16, fill: C.ink }) }) });
    (s.legend || []).forEach(function (t, i) { var y = 414 + i * 24; E('rect', { x: px, y: y - 14, width: 18, height: 18, rx: 3, fill: [C.main, C.g40, '#D9B49A', C.warn][i], 'data-ok': 1 }, svg); T(svg, px + 28, y, t, { 'font-size': 16, fill: C.sub }) });
  };
})();
