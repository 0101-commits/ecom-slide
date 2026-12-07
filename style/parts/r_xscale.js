/* xscale(정식 부품) — 크기 비교 줌. 큰 것에서 작은 것까지 가로 한 줄: 둥근 판(칸 격자) → 칸 한 개(내부 칸) → 가장 작은 자리 격자.
   칸 하나를 연한 사다리꼴로 다음 그림에 이음. 치수선과 값은 대상 바로 위, 이름은 아래. 격자 칸은 꾸밈 면(data-ok).
   objs[{name, dim, sub}]  대상 3(큰 것부터)   ratios[2]  줄어드는 배율 두 칸   count  둥근 판 오른쪽 위 개수 글   impl  시사점 한 줄 */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  function dimLine(g, x1, x2, y, t) {
    E('path', { d: 'M' + x1 + ' ' + (y - 7) + ' V' + (y + 7) + ' M' + x2 + ' ' + (y - 7) + ' V' + (y + 7) + ' M' + x1 + ' ' + y + ' H' + x2, stroke: C.sub, 'stroke-width': 1.5, fill: 'none' }, g);
    var w = h.textW(t, 18, true) + 16, cx = (x1 + x2) / 2, up = (x2 - x1) < w + 30;
    if (!up) E('rect', { x: cx - w / 2, y: y - 14, width: w, height: 28, fill: '#FFFFFF' }, g);
    T(g, cx, up ? y - 14 : y + 6, t, { 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 800, fill: C.ink });
  }
  ECOM.parts.xscale = function (bd, s, ctx) {
    var svg = ctx.svg(512), O = (s.objs || []).slice(0, 3), CY = 236;
    /* 1 웨이퍼 */
    var wx = 170, wr = 150, cell = 28.5, g1 = h.at(svg, 0, { 'data-fx': 'fade', 'data-ms': 500 }), hit = null, n = 0;
    E('circle', { cx: wx, cy: CY, r: wr, fill: C.light, 'data-ok': 1 }, g1);
    for (var i = -6; i < 6; i++) for (var j = -6; j < 6; j++) {
      var x0 = wx + i * cell + 1, y0 = CY + j * cell + 1, far = 0;
      [[0, 0], [cell, 0], [0, cell], [cell, cell]].forEach(function (p) { var dx = x0 + p[0] - wx, dy = y0 + p[1] - CY; far = Math.max(far, Math.sqrt(dx * dx + dy * dy)) });
      if (far > wr - 4) continue; n++;
      var on = (i === 2 && j === -1);
      E('rect', { x: x0, y: y0, width: cell - 2.5, height: cell - 2.5, fill: on ? C.main : C.gray, 'data-ok': 1 }, g1);
      if (on) hit = [x0, y0];
    }
    E('rect', { x: wx - 10, y: CY + wr - 4, width: 20, height: 6, fill: '#FFFFFF' }, g1);
    /* 2 다이 */
    var dx = 470, ds = 236, dy0 = CY - ds / 2, g2 = h.at(svg, 900, { 'data-fx': 'zoom', 'data-ms': 500 });
    E('path', { d: 'M' + (hit[0] + cell - 2) + ' ' + hit[1] + ' L' + dx + ' ' + dy0 + ' L' + dx + ' ' + (dy0 + ds) + ' L' + (hit[0] + cell - 2) + ' ' + (hit[1] + cell - 2) + ' Z', fill: C.g08, 'data-at': 700, 'data-fx': 'fade' }, svg);
    E('rect', { x: dx, y: dy0, width: ds, height: ds, fill: C.main, 'data-ok': 1 }, g2);
    var m = 14, bw = (ds - m * 2 - 7 * 6) / 8, bh = (ds - m * 2 - 60 - 6 * 6) / 7, hit2 = null;
    for (var r = 0; r < 7; r++) for (var c = 0; c < 8; c++) {
      var bx = dx + m + c * (bw + 6), by = dy0 + m + 30 + r * (bh + 6), on2 = (r === 2 && c === 6);
      E('rect', { x: bx, y: by, width: bw, height: bh, fill: on2 ? '#FFFFFF' : C.g65, 'data-ok': 1 }, g2);
      if (on2) hit2 = [bx, by, bw, bh];
    }
    E('rect', { x: dx + m, y: dy0 + m, width: ds - m * 2, height: 22, fill: C.dark, 'data-ok': 1 }, g2);
    E('rect', { x: dx + m, y: dy0 + ds - m - 22, width: ds - m * 2, height: 22, fill: C.dark, 'data-ok': 1 }, g2);
    /* 3 트랜지스터 자리 */
    var tx = 900, ts = 236, ty0 = CY - ts / 2, g3 = h.at(svg, 1800, { 'data-fx': 'zoom', 'data-ms': 500 });
    E('path', { d: 'M' + (hit2[0] + hit2[2]) + ' ' + hit2[1] + ' L' + tx + ' ' + ty0 + ' L' + tx + ' ' + (ty0 + ts) + ' L' + (hit2[0] + hit2[2]) + ' ' + (hit2[1] + hit2[3]) + ' Z', fill: C.g08, 'data-at': 1600, 'data-fx': 'fade' }, svg);
    E('rect', { x: tx, y: ty0, width: ts, height: ts, fill: '#FFFFFF', stroke: C.axis, 'stroke-width': 1.5, 'data-ok': 1 }, g3);
    var k = 4, cs = ts / k;
    for (var a = 0; a < k; a++) for (var b = 0; b < k; b++) {
      var cx0 = tx + a * cs, cy0 = ty0 + b * cs, on3 = (a === 1 && b === 1);
      E('rect', { x: cx0 + 6, y: cy0 + 14, width: cs - 12, height: cs - 28, rx: 3, fill: on3 ? C.g18 : C.paper, 'data-ok': 1 }, g3);
      E('rect', { x: cx0 + cs / 2 - 5, y: cy0 + 6, width: 10, height: cs - 12, rx: 2, fill: on3 ? C.main : C.gray, 'data-ok': 1 }, g3);
    }
    E('rect', { x: tx + cs, y: ty0 + cs, width: cs, height: cs, fill: 'none', stroke: C.main, 'stroke-width': 3, 'data-ok': 1 }, g3);
    /* 치수선(위)과 이름(아래) */
    var spans = [[wx - wr, wx + wr], [dx, dx + ds], [tx + cs, tx + cs * 2]], cxs = [wx, dx + ds / 2, tx + ts / 2];
    O.forEach(function (o, i) {
      var g = h.at(svg, 300 + i * 900, { 'data-fx': 'fade', 'data-ms': 360 });
      dimLine(g, spans[i][0], spans[i][1], i === 0 ? CY - wr - 30 : CY - 148, o.dim || '');
      T(g, cxs[i], CY + 186, o.name, { 'text-anchor': 'middle', 'font-size': 20, 'font-weight': 800, fill: C.ink });
      T(g, cxs[i], CY + 212, o.sub, { 'text-anchor': 'middle', 'font-size': 16, fill: C.sub });
    });
    /* 줄어드는 배율 */
    (s.ratios || []).slice(0, 2).forEach(function (t, i) { var g = h.at(svg, 1200 + i * 900, { 'data-fx': 'fade' }), x = i ? 788 : 380, y = CY + 150;
      var w = h.textW(t, 16, true) + 22; E('rect', { x: x - w / 2, y: y - 18, width: w, height: 26, rx: 13, fill: C.g18 }, g);
      T(g, x, y, t, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.dark }) });
    if (s.count) { var gc = h.at(svg, 600, { 'data-fx': 'fade' });
      T(gc, wx + wr - 4, CY - wr + 24, s.count, { 'font-size': 16, 'font-weight': 700, fill: C.main }) }
    if (s.impl) { var gi = h.at(svg, 2800, { 'data-fx': 'rise' });
      E('rect', { x: 0, y: 476, width: 64, height: 28, rx: 6, fill: C.g18 }, gi);
      T(gi, 32, 496, '시사점', { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.dark });
      T(gi, 80, 497, s.impl, { 'font-size': 18, 'font-weight': 700, fill: C.ink }) }
  };
})();
