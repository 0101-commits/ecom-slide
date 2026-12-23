/* xflow — 실물 모형 관계도: 대상마다 모형 그림 하나, 사이를 이름 붙은 화살표로 이음.
   nodes[{img, x, y, w, h, t, s[], tx, ty}] 모형과 이름, cards[{x, y, w, h, t, s[], c}] 글 상자, flows[{p:[[x,y]...], n, t, s[], lx, ly, a, c:'warn', dash, cut:[x,y]}] 화살표(cut = 끊긴 자리), mid{x, y, t, s[]} 가운데 글, impl */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  ECOM.parts.xflow = function (bd, s, ctx) {
    var svg = ctx.svg(512);
    (s.nodes || []).forEach(function (o, i) { var g = h.at(svg, i * 350, { 'data-fx': 'fade' }), tx = o.tx == null ? o.x + o.w / 2 : o.tx; E('image', { href: o.img, x: o.x, y: o.y, width: o.w, height: o.h }, g); T(g, tx, o.ty, o.t, { 'text-anchor': 'middle', 'font-size': 20, 'font-weight': 800, fill: C.ink }); (o.s || []).forEach(function (l, k) { T(g, tx, o.ty + 23 + k * 21, l, { 'text-anchor': 'middle', 'font-size': 16, fill: C.sub }) }) });
    (s.cards || []).forEach(function (o, i) { var g = h.at(svg, 1200 + i * 250, { 'data-fx': 'rise' }); E('rect', { x: o.x, y: o.y, width: o.w, height: o.h, rx: 12, fill: o.c === 'main' ? C.g08 : '#F3F5F4', stroke: o.c === 'main' ? C.main : C.axis, 'stroke-width': 1.5, 'data-ok': 1 }, g); T(g, o.x + o.w / 2, o.y + 30, o.t, { 'text-anchor': 'middle', 'font-size': 20, 'font-weight': 800, fill: o.c === 'main' ? C.main : C.ink }); (o.s || []).forEach(function (l, k) { T(g, o.x + o.w / 2, o.y + 55 + k * 22, l, { 'text-anchor': 'middle', 'font-size': 16, fill: C.ink }) }) });
    (s.flows || []).forEach(function (o, i) {
      var g = h.at(svg, 1500 + i * 450, { 'data-fx': 'fade' }), col = o.c === 'warn' ? C.warn : C.main, p = o.p, n = p.length, a = p[n - 2], b = p[n - 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / L, uy = (b[1] - a[1]) / L, q = [b[0] - ux * 16, b[1] - uy * 16];
      E('path', { d: 'M' + p.slice(0, n - 1).concat([q]).map(function (v) { return v.join(' ') }).join('L'), stroke: col, 'stroke-width': 5, fill: 'none', 'stroke-linejoin': 'round', 'stroke-dasharray': o.dash ? '11 8' : 'none' }, g);
      E('path', { d: 'M' + b[0] + ' ' + b[1] + 'L' + (q[0] - uy * 11 - ux * 4) + ' ' + (q[1] + ux * 11 - uy * 4) + 'L' + (q[0] + uy * 11 - ux * 4) + ' ' + (q[1] - ux * 11 - uy * 4) + 'Z', fill: col }, g);
      if (o.cut) { E('circle', { cx: o.cut[0], cy: o.cut[1], r: 17, fill: '#fff', stroke: C.warn, 'stroke-width': 3 }, g); E('path', { d: 'M' + (o.cut[0] - 7) + ' ' + (o.cut[1] - 7) + 'l14 14m0 -14l-14 14', stroke: C.warn, 'stroke-width': 4, fill: 'none' }, g) }
      T(g, o.lx, o.ly, (o.n ? o.n + '  ' : '') + o.t, { 'text-anchor': o.a || 'middle', 'font-size': 18, 'font-weight': 800, fill: col }); (o.s || []).forEach(function (l, k) { T(g, o.lx, o.ly + 23 + k * 21, l, { 'text-anchor': o.a || 'middle', 'font-size': 16, fill: C.sub }) }) });
    if (s.mid) { var g = h.at(svg, 3400, { 'data-fx': 'zoom' }); T(g, s.mid.x, s.mid.y, s.mid.t, { 'text-anchor': 'middle', 'font-size': 24, 'font-weight': 800, fill: C.ink }); s.mid.s.forEach(function (l, k) { T(g, s.mid.x, s.mid.y + 28 + k * 24, l, { 'text-anchor': 'middle', 'font-size': 18, fill: C.ink }) }) }
    if (s.impl) T(h.at(svg, 3600, { 'data-fx': 'rise' }), 0, 504, s.impl, { 'font-size': 18, 'font-weight': 700, fill: C.dark });
  };
})();
