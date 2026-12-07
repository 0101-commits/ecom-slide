/* isogrow(정식 부품) — 등각 장면에서 있던 것은 선, 새로 더하는 것은 면. 있던 건물 = 흰 면 + 회색 선, 새 건물 = 무광 초록 3면(위 밝게, 왼앞 중간, 오른앞 짙게).
   오른쪽 값 칸도 같은 말로: 있던 몫 = 선 막대, 늘어난 몫 = 면 막대. 왼쪽 그림은 땅 판 520 × 280(등각 단위) + 가운데 길(깊이 116~136).
   blds[{kind, x, y, w, d, h, add, n, t}]  자리(x, y), 크기(w, d), 높이(h). kind: hall(지붕 설비와 줄눈이 있는 큰 동, 6까지) | box(작은 설비) | gens(같은 상자 n개를 깊이 28 간격 한 줄)
                          add = 새로 더하는 것(면), 없으면 있던 것(선). t = 그 상자 앞 작은 이름(초록 굵게)
   old{t, s}  있던 것 이름표(그림 왼쪽 아래)   added{t, s}  새것 이름표(첫 새 hall 위)
   bars{t, unit, max, rows[{t, v, add}], note}  값 막대 두 줄: v = 있던 몫(선 막대), add = 늘어난 몫(면 막대, 끝에 +값). unit 은 값 뒤에 붙임
   legend[선 뜻, 면 뜻]  범례 두 칸   impl[2줄] 시사점 */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  var OX = 300, OY = 100, CS = 0.866, SN = 0.5;
  function P(x, y, z) { return [OX + (x - y) * CS, OY + (x + y) * SN - (z || 0)] }
  function poly(g, pts, a) { a.d = 'M' + pts.map(function (p) { return p[0].toFixed(1) + ' ' + p[1].toFixed(1) }).join(' L') + ' Z'; return E('path', a, g) }
  var SOLID = { top: '#99C7B9', left: '#4D9E83', right: '#00744F' };
  function box(g, x, y, z, w, d, hh, solid) {
    var A = P(x, y, z + hh), B = P(x + w, y, z + hh), Cc = P(x + w, y + d, z + hh), D = P(x, y + d, z + hh), Bb = P(x + w, y, z), Cb = P(x + w, y + d, z), Db = P(x, y + d, z);
    var ln = solid ? {} : { stroke: C.axis, 'stroke-width': 1.5, 'stroke-linejoin': 'round' };
    poly(g, [D, Cc, Cb, Db], Object.assign({ fill: solid ? SOLID.left : '#FFFFFF' }, ln));
    poly(g, [B, Cc, Cb, Bb], Object.assign({ fill: solid ? SOLID.right : '#FFFFFF' }, ln));
    poly(g, [A, B, Cc, D], Object.assign({ fill: solid ? SOLID.top : '#FFFFFF' }, ln));
  }
  /* 큰 동 하나: 몸체 + 지붕 설비 줄 + 앞면 세로 줄눈 */
  function hall(g, x, y, w, d, hh, solid) {
    box(g, x, y, 0, w, d, hh, solid);
    for (var i = 0; i < 5; i++) { var fx = x + 14 + i * (w - 28) / 4; var p0 = P(fx, y + d, 8), p1 = P(fx, y + d, hh - 8); E('line', { x1: p0[0], y1: p0[1], x2: p1[0], y2: p1[1], stroke: solid ? '#7FB8A3' : C.line, 'stroke-width': 1.5 }, g) }
    for (var j = 0; j < 4; j++) box(g, x + 12 + j * (w - 24) / 4, y + 16, hh, (w - 24) / 4 - 8, d - 32, 7, solid);
  }
  function draw(g, b) {
    if (b.kind === 'hall') hall(g, b.x, b.y, b.w, b.d, b.h, !!b.add);
    else if (b.kind === 'gens') for (var t = 0; t < (b.n || 3); t++) box(g, b.x, b.y + t * 28, 0, b.w, b.d, b.h, !!b.add);
    else box(g, b.x, b.y, 0, b.w, b.d, b.h, !!b.add);
  }
  ECOM.parts.isogrow = function (bd, s, ctx) {
    var svg = ctx.svg(512), nh = 0;
    var B = (s.blds || []).filter(function (b) { return b.kind !== 'hall' || ++nh <= 6 });
    /* 땅 판 + 가운데 길 */
    var g0 = h.at(svg, 0, { 'data-fx': 'fade', 'data-ms': 400 });
    poly(g0, [P(0, 0), P(520, 0), P(520, 280), P(0, 280)], { fill: C.paper });
    poly(g0, [P(0, 116), P(520, 116), P(520, 136), P(0, 136)], { fill: C.line });
    /* 있던 것(선) 먼저 한꺼번에, 새것(면)은 하나씩 */
    var gE = h.at(svg, 300, { 'data-fx': 'fade', 'data-ms': 500 }), k = 0;
    B.forEach(function (b) { if (!b.add) draw(gE, b) });
    B.forEach(function (b) { if (b.add) draw(h.at(svg, 1200 + 300 * k++, { 'data-fx': 'rise', 'data-ms': 460 }), b) });
    /* 그림 위 이름표 */
    var gL = h.at(svg, 2500, { 'data-fx': 'fade', 'data-ms': 320 });
    if (s.old) { T(gL, 30, 300, s.old.t || '', { 'font-size': 18, 'font-weight': 700, fill: C.mute }); if (s.old.s) T(gL, 30, 324, s.old.s, { 'font-size': 16, fill: C.mute }) }
    var first = B.filter(function (b) { return b.add && b.kind === 'hall' })[0];
    if (s.added && first) { var pn = P(first.x, first.y, 70);
      T(gL, pn[0] + 10, pn[1] - 64, s.added.t || '', { 'font-size': 18, 'font-weight': 700, fill: C.main });
      if (s.added.s) T(gL, pn[0] + 10, pn[1] - 40, s.added.s, { 'font-size': 16, fill: C.sub }) }
    B.forEach(function (b) { if (!b.t) return; var dd = b.kind === 'gens' ? ((b.n || 3) - 1) * 28 + b.d : b.d, ps = P(b.x + 12, b.y + dd + 10, 0);
      T(gL, ps[0] + 14, ps[1] + 22, b.t, { 'font-size': 16, 'font-weight': 700, fill: C.dark }) });
    /* 오른쪽 값 칸: 같은 선, 면 말로 그린 막대 */
    var X0 = 800, W = 280, bs = s.bars, rows = ((bs && bs.rows) || []).slice(0, 2), un = (bs && bs.unit) || '';
    if (rows.length) {
      var mx = bs.max || Math.max.apply(null, rows.map(function (r) { return (r.v || 0) + (r.add || 0) })) || 1, sc = W / mx, gv = h.at(svg, 2900, { 'data-fx': 'fade', 'data-ms': 360 });
      T(gv, X0, 120, bs.t || '', { 'font-size': 18, 'font-weight': 700, fill: C.ink });
      rows.forEach(function (r, i) {
        var y = 146 + i * 50, bw = (r.v || 0) * sc;
        T(gv, X0, y + 16, r.t || '', { 'font-size': 16, fill: C.sub });
        E('rect', { x: X0 + 70, y: y, width: bw, height: 24, fill: '#FFFFFF', stroke: C.axis, 'stroke-width': 1.5 }, gv);
        if (r.add) {
          E('rect', { x: X0 + 70 + bw, y: y, width: r.add * sc, height: 24, fill: C.main, 'data-at': 3300, 'data-fx': 'growx', 'data-ms': 600 }, svg);
          T(svg, X0 + 70 + bw + r.add * sc - 4, y + 18, '+' + h.nf(r.add) + un, { 'text-anchor': 'end', 'font-size': 16, 'font-weight': 700, fill: '#FFFFFF', 'data-at': 3800, 'data-fx': 'fade', 'data-ms': 300 });
        } else T(gv, X0 + 70 + bw + 10, y + 18, h.nf(r.v || 0) + un, { 'font-size': 18, 'font-weight': 700, fill: C.mute });
      });
      if (bs.note) T(gv, X0 + 70, 252, bs.note, { 'font-size': 16, fill: C.sub });
    }
    /* 범례: 선 = 있던 것, 면 = 새것 */
    if (s.legend && s.legend.length) {
      var gk = h.at(svg, 3000, { 'data-fx': 'fade', 'data-ms': 300 });
      E('rect', { x: X0, y: 300, width: 16, height: 16, fill: '#FFFFFF', stroke: C.axis, 'stroke-width': 1.5 }, gk);
      T(gk, X0 + 26, 314, s.legend[0], { 'font-size': 16, fill: C.sub });
      if (s.legend[1]) { E('rect', { x: X0 + 150, y: 300, width: 16, height: 16, fill: C.main }, gk); T(gk, X0 + 176, 314, s.legend[1], { 'font-size': 16, fill: C.sub }) }
    }
    /* 시사점 */
    var im = [].concat(s.impl || []);
    if (im.length) {
      var gi = h.at(svg, 4000, { 'data-fx': 'rise', 'data-ms': 360 });
      E('rect', { x: X0, y: 380, width: 64, height: 28, rx: 6, fill: C.g18 }, gi);
      T(gi, X0 + 32, 400, '시사점', { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.dark });
      im.slice(0, 2).forEach(function (t, i) { T(gi, X0, 440 + i * 26, t, { 'font-size': 18, 'font-weight': 700, fill: C.ink }) });
    }
  };
})();
