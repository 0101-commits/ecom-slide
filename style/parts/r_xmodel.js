/* xmodel — 실물 모형 장: 입체 모형 그림 위에 지시선 이름표나 번호, 오른쪽 읽는 칸.
   img, box[x,y,w,h], labels[{p:[가로 비율, 세로 비율], x, y, val, t, s, a:'start|middle|end', c}] 지시선 이름표, nums[{p, n}] 번호 점, list[{n, t, s}] 번호 풀이, side[{val, t}] 읽는 칸 3, rows[{c, t, v, hi}] 색 이름과 값, sx 오른쪽 칸 시작, lines[{p, q, t}] 기준 점선, impl */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  ECOM.parts.xmodel = function (bd, s, ctx) {
    var svg = ctx.svg(512), b = s.box, sx = s.sx || 820, sw = 1168 - sx, pt = function (p) { return [b[0] + p[0] * b[2], b[1] + p[1] * b[3]] };
    E('image', { href: s.img, x: b[0], y: b[1], width: b[2], height: b[3] }, h.at(svg, 0, { 'data-fx': 'fade', 'data-ms': 700 }));
    (s.labels || []).forEach(function (o, i) {
      var g = h.at(svg, 600 + i * 260, { 'data-fx': 'fade' }), a = o.a || 'start', y = o.y;
      if (o.p && !o.bare) { var q = pt(o.p), ly = o.ly == null ? o.y - 6 : o.ly, lx = o.lx == null ? o.x : o.lx; E('path', { d: 'M' + q[0] + ' ' + q[1] + (o.via ? 'L' + o.via[0] + ' ' + o.via[1] : '') + 'L' + lx + ' ' + ly, stroke: C.ink, 'stroke-width': 1.5, fill: 'none' }, g); E('circle', { cx: q[0], cy: q[1], r: 4.5, fill: '#fff', stroke: C.ink, 'stroke-width': 1.5 }, g) }
      if (o.t) { T(g, o.x, y, o.t, { 'text-anchor': a, 'font-size': 18, 'font-weight': 800, fill: C.ink }); y += 28 }
      if (o.val) { T(g, o.x, y, o.val, { 'text-anchor': a, 'font-size': 26, 'font-weight': 800, fill: o.c === 'warn' ? C.warn : C.main }); y += 24 }
      [].concat(o.s || []).forEach(function (l) { T(g, o.x, y - 2, l, { 'text-anchor': a, 'font-size': 16, fill: C.sub }); y += 22 });
    });
    (s.lines || []).forEach(function (o, i) { var q = pt(o.p), r = pt(o.q), g = h.at(svg, 900 + i * 250, { 'data-fx': 'fade' }); E('path', { d: 'M' + q[0] + ' ' + q[1] + 'L' + r[0] + ' ' + r[1], stroke: C.ink, 'stroke-width': 2, 'stroke-dasharray': '7 6', fill: 'none' }, g); if (o.t) T(g, q[0] - 10, q[1] + 6, o.t, { 'text-anchor': 'end', 'font-size': 18, 'font-weight': 800, fill: C.ink }) }); /* 기준선 */
    function dot(g, x, y, n) { E('circle', { cx: x, cy: y, r: 14, fill: C.dark, stroke: '#fff', 'stroke-width': 1.5 }, g); T(g, x, y + 6, String(n), { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 800, fill: '#fff' }) }
    (s.nums || []).forEach(function (o, i) { var q = pt(o.p); dot(h.at(svg, 700 + i * 300, { 'data-fx': 'zoom' }), q[0], q[1], o.n) });
    var L = s.list || [], st = 500 / Math.max(1, L.length); L.forEach(function (o, i) { var g = h.at(svg, 700 + i * 300, { 'data-fx': 'rise' }), y = 14 + i * st; dot(g, sx + 14, y + 6, o.n); T(g, sx + 42, y + 12, o.t, { 'font-size': 18, 'font-weight': 800, fill: C.ink }); h.wrap(o.s, 16, sw - 42).slice(0, 2).forEach(function (l, k) { T(g, sx + 42, y + 37 + k * 22, l, { 'font-size': 16, fill: C.sub }) }) });
    (s.side || []).slice(0, 3).forEach(function (o, i) { var g = h.at(svg, 1400 + i * 350, { 'data-fx': 'rise' }), y = (s.sy || 92) + i * 146; E('path', { d: 'M' + sx + ' ' + (y - 48) + 'H1168', stroke: C.axis, 'stroke-width': 1.5 }, g); T(g, sx, y, o.val, { 'font-size': 36, 'font-weight': 800, fill: i ? C.ink : C.main }); h.wrap(o.t, 18, sw).slice(0, 3).forEach(function (l, k) { T(g, sx, y + 32 + k * 25, l, { 'font-size': 18, fill: C.ink }) }) });
    var CC = { main: C.main, dark: '#5A625E', warn: C.warn, g40: C.g40, g65: C.g65, tan: '#D9B49A', white: '#E6E9E7' };
    (s.rows || []).forEach(function (o, i) { var g = h.at(svg, 900 + i * 180, { 'data-fx': 'fade' }), y = 34 + i * 54; E('rect', { x: sx, y: y - 17, width: 22, height: 22, rx: 4, fill: CC[o.c], 'data-ok': 1 }, g); T(g, sx + 36, y, o.t, { 'font-size': 18, 'font-weight': o.hi ? 800 : 500, fill: C.ink }); T(g, 1168, y + 2, o.v, { 'text-anchor': 'end', 'font-size': o.hi ? 26 : 20, 'font-weight': 800, fill: o.c === 'warn' ? C.warn : o.hi ? C.main : C.ink }); E('path', { d: 'M' + sx + ' ' + (y + 19) + 'H1168', stroke: C.axis, 'stroke-width': 1.5 }, g) });
    if (s.impl) h.wrap(s.impl, 18, s.implw || 1168).forEach(function (l, k) { T(h.at(svg, 2400, { 'data-fx': 'rise' }), s.implx || 0, (s.imply || 500) + k * 25, l, { 'font-size': 18, 'font-weight': 700, fill: C.dark }) });
  };
})();
