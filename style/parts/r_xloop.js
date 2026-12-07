/* xloop(정식 부품) — 되짚기 고리 연표(현재 → 과거 → 현재). 지금 점에서 위로 크게 거슬러 올라가 과거 첫 점에 닿고(1), 축을 따라 다시 내려와(2) 지금으로 돌아옴(3).
   축은 비례가 아니라 정거장 간격, 칸 사이 날 수는 축 위 글. 오른쪽 = 지금 점에서 화살로 이은 숫자 판(좌우가 다른 차트가 되지 않게 이음).
   stops[3]{d, t, s, now}  정거장 셋(왼쪽부터 과거 첫 점, 가운데, 지금), now = 지금 점은 갈색
   gaps[2]  정거장 사이 기간 글(예 「2주」)   band{from, to, t}  두 정거장 사이 띠(유예, 협상 기간 등)
   loopText[3]  고리 번호 1, 2, 3 옆 짧은 글
   side{title, sub, link, a{lab, v}, b{lab, v}, unit, calc[{t, v}]}  오른쪽 숫자 판(막대 둘 + 계산 줄 0~3, link = 지금 점에서 판으로 이은 화살 글) */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  function W(g, x, y, s, fs, mw, a, lh) { a = a || {}; lh = lh || 1.35; var L = h.wrap(s, fs, mw, +a['font-weight'] >= 700);
    T(g, x, y, L.join('\n'), Object.assign({ 'font-size': fs, lh: lh }, a)); return L.length * fs * lh }
  function num(g, cx, cy, n, bg) { E('circle', { cx: cx, cy: cy, r: 14, fill: bg || C.ink }, g);
    T(g, cx, cy + 6, n, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 800, fill: '#FFFFFF' }) }
  ECOM.parts.xloop = function (bd, s, ctx) {
    var svg = ctx.svg(512), AY = 250, X = [60, 270, 590], P = s.stops;
    /* 유예 띠 */
    if (s.band) { var gb = h.at(svg, 200, { 'data-fx': 'fade' }), b0 = X[s.band.from], b1 = X[s.band.to];
      E('rect', { x: b0, y: AY - 34, width: b1 - b0, height: 34, fill: C.g18 }, gb);
      T(gb, (b0 + b1) / 2, AY - 11, s.band.t, { 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 700, fill: C.dark }) }
    /* 축 */
    var ga = h.at(svg, 0, {});
    E('line', { x1: 20, x2: 700, y1: AY, y2: AY, stroke: C.axis, 'stroke-width': 3 }, ga);
    (s.gaps || []).forEach(function (t, i) { if (!t) return; T(ga, (X[i] + X[i + 1]) / 2, AY + 28, t, { 'text-anchor': 'middle', 'font-size': 16, fill: C.mute }) });
    /* 정거장과 카드 */
    P.forEach(function (p, i) {
      var g = h.at(svg, 400 + i * 250, { 'data-fx': 'rise' }), x = X[i];
      E('circle', { cx: x, cy: AY, r: p.now ? 12 : 9, fill: p.now ? C.warn : C.main, stroke: '#FFFFFF', 'stroke-width': 3 }, g);
      var cy = AY + 52, cw = i === 2 ? 180 : 190;
      T(g, x - 16, cy + 8, p.d, { 'font-size': 20, 'font-weight': 800, fill: p.now ? C.warn : C.main });
      W(g, x - 16, cy + 38, p.t, 18, cw, { 'font-weight': 700, fill: C.ink }, 1.3);
      W(g, x - 16, cy + 38 + h.wrap(p.t, 18, cw, true).length * 18 * 1.3 + 6, p.s, 16, cw, { fill: C.sub }, 1.35);
    });
    /* 고리: 지금 → 위로 거슬러 첫 점 → 축 따라 돌아옴 */
    var gl = h.at(svg, 1300, {}), x0 = X[0], x2 = X[2], top = 56;
    var d = 'M' + x2 + ' ' + (AY - 44) + ' C' + x2 + ' ' + top + ' ' + (x2 - 80) + ' ' + top + ' ' + (x2 - 160) + ' ' + top + ' H' + (x0 + 90) + ' C' + (x0 + 20) + ' ' + top + ' ' + x0 + ' ' + (top + 40) + ' ' + x0 + ' ' + (AY - 52);
    E('path', { d: d, fill: 'none', stroke: C.ink, 'stroke-width': 3, 'stroke-dasharray': '9 7', 'data-fx': 'draw', 'data-ms': 700 }, gl);
    h.tri(gl, x0, AY - 46, false, 9, C.ink, {});
    var gt = h.at(svg, 2000, { 'data-fx': 'fade' }), lt = s.loopText || [];
    num(gt, (x0 + x2) / 2 - 150, top - 24, '1'); T(gt, (x0 + x2) / 2 - 126, top - 18, lt[0] || '', { 'font-size': 18, 'font-weight': 700, fill: C.ink });
    num(gt, (X[0] + X[1]) / 2, AY - 64, '2'); T(gt, (X[0] + X[1]) / 2 + 22, AY - 58, lt[1] || '', { 'font-size': 16, fill: C.sub });
    num(gt, x2 + 40, AY - 64, '3', C.warn); T(gt, x2 + 62, AY - 58, lt[2] || '', { 'font-size': 16, 'font-weight': 700, fill: C.warn });
    /* 오른쪽 숫자 판 + 이음 화살 */
    var S = s.side; if (!S) return;
    var RX = 800, RW = 368, gs = h.at(svg, 2400, { 'data-fx': 'rise', 'data-ms': 420 });
    E('path', { d: 'M' + (x2 + 14) + ' ' + AY + ' H' + (RX - 12), stroke: C.warn, 'stroke-width': 3 }, gs);
    h.tri(gs, RX - 10, AY, false, 8, C.warn, { transform: 'rotate(-90 ' + (RX - 10) + ' ' + AY + ')' });
    T(gs, (x2 + RX) / 2 + 6, AY - 10, S.link, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.warn });
    E('rect', { x: RX, y: 20, width: RW, height: 480, rx: 10, fill: C.paper }, gs);
    T(gs, RX + 22, 54, S.title, { 'font-size': 20, 'font-weight': 800, fill: C.ink });
    T(gs, RX + 22, 80, S.sub, { 'font-size': 16, fill: C.mute });
    var bx = [RX + 70, RX + 220], base = 330, mx = Math.max(S.a.v, S.b.v), bh = 190, bw = 90;
    [S.a, S.b].forEach(function (b, k) { var hh = bh * b.v / mx, gk = h.at(svg, 2700 + k * 300, { 'data-fx': 'grow' });
      E('rect', { x: bx[k], y: base - hh, width: bw, height: hh, fill: k ? C.warn : C.g40 }, gk);
      T(gk, bx[k] + bw / 2, base - hh - 12, h.nf(b.v) + S.unit, { 'text-anchor': 'middle', 'font-size': 26, 'font-weight': 800, fill: k ? C.warn : C.dark });
      T(gk, bx[k] + bw / 2, base + 26, b.lab, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.sub }) });
    E('line', { x1: RX + 40, x2: RX + RW - 40, y1: base, y2: base, stroke: C.axis, 'stroke-width': 1.5 }, gs);
    var gc = h.at(svg, 3300, { 'data-fx': 'fade' });
    E('line', { x1: RX + 22, x2: RX + RW - 22, y1: 384, y2: 384, stroke: C.line, 'stroke-width': 1.5 }, gc);
    (S.calc || []).forEach(function (c, k) { var yy = 414 + k * 32;
      T(gc, RX + 22, yy, c.t, { 'font-size': 16, fill: C.sub }); T(gc, RX + RW - 22, yy, c.v, { 'text-anchor': 'end', 'font-size': 18, 'font-weight': 800, fill: k ? C.warn : C.ink }) });
  };
})();
