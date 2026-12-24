/* xlanes — 갈래 길: 한 줄기가 한 시점에서 여러 갈래로 나뉨, 굵기 = 비율. stem(왼쪽 줄기 이름 [줄]), at(갈라지는 시점), end(끝 시점), lanes[{v, t, big, s[], c:'main|g40|gray', gap(끊긴 틈 = 새 계약), h(글 칸 높이)}] 합 100, foot[{val, t}] 아래 3 */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  ECOM.parts.xlanes = function (bd, s, ctx) {
    var svg = ctx.svg(512), K = 2.5, x0 = 0, x1 = 210, x2 = 380, x3 = 1060, H = 100 * K, gapY = 26, n = s.lanes.length, top = 40, sy = top + (gapY * (n - 1)) / 2, a = sy, b = top;
    [[x1, s.at], [x3, s.end]].forEach(function (o) { E('path', { d: 'M' + o[0] + ' 24V' + (top + H + gapY * (n - 1) + 8), stroke: C.mute, 'stroke-width': 1.5, 'stroke-dasharray': '4 5' }, svg); T(svg, o[0], 14, o[1], { 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 800, fill: C.ink }) });
    var g0 = h.at(svg, 0, { 'data-fx': 'fade' }); E('rect', { x: x0, y: sy, width: x1 - x0, height: H, rx: 6, fill: C.g18, 'data-ok': 1 }, g0); s.stem.forEach(function (l, k) { T(g0, x0 + 20, sy + H / 2 - (s.stem.length - 1) * 12 + k * 26 + 6, l, { 'font-size': k ? 16 : 20, 'font-weight': k ? 500 : 800, fill: C.ink }) });
    s.lanes.forEach(function (o, i) { var w = o.v * K, g = h.at(svg, 600 + i * 450, { 'data-fx': 'fade' }), F = o.c === 'main' ? C.main : o.c === 'g40' ? C.g40 : C.mute, m = (x1 + x2) / 2, st = o.gap ? x1 + 16 : x1;
      E('path', { d: 'M' + st + ' ' + a + 'C' + m + ' ' + a + ' ' + m + ' ' + b + ' ' + x2 + ' ' + b + 'H' + (x3 - 14) + 'L' + (x3 + 14) + ' ' + (b + w / 2) + 'L' + (x3 - 14) + ' ' + (b + w) + 'H' + x2 + 'C' + m + ' ' + (b + w) + ' ' + m + ' ' + (a + w) + ' ' + st + ' ' + (a + w) + 'Z', fill: F, 'data-ok': 1 }, g);
      var W = o.c === 'main' ? '#fff' : C.ink, cy = b + w / 2;
      if (w > 60) { T(g, x2 + 16, cy + 12, o.big, { 'font-size': 36, 'font-weight': 800, fill: W }); T(g, x2 + 120, cy - (o.s.length ? 12 : -6), o.t, { 'font-size': 20, 'font-weight': 800, fill: W }); o.s.forEach(function (l, k) { T(g, x2 + 120, cy + 15 + k * 23, l, { 'font-size': 17, fill: W }) }) }
      else T(g, x2 + 16, b + w + 21, o.big + '  ' + o.t, { 'font-size': 17, 'font-weight': 700, fill: C.sub });
      a += w; b += w + gapY });
    (s.foot3 || []).slice(0, 3).forEach(function (o, k) { var X = k * 400, g = h.at(svg, 2200 + k * 300, { 'data-fx': 'rise' }); E('path', { d: 'M' + X + ' 396H' + (X + 368), stroke: C.axis, 'stroke-width': 1.5 }, g); T(g, X, 434, o.val, { 'font-size': 28, 'font-weight': 800, fill: k ? C.ink : C.main }); h.wrap(o.t, 17, 368).slice(0, 2).forEach(function (l, q) { T(g, X, 462 + q * 23, l, { 'font-size': 17, fill: C.ink }) }) });
  };
})();
