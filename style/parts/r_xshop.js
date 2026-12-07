/* xshop(정식 부품) — 비유 그림: 식당 장부로 본 공헌이익(폭포). 왼쪽 = 폭포 셋(매상 → 빠지는 돈 → 남는 돈), 막대마다 위 = 비유 말, 아래 = 표준 용어와 실제 값.
   오른쪽 = 남는 돈 부분만 크게 펼친 폭포(남는 돈 − 고정비 = 영업이익). 위에는 비유 말, 아래에는 표준 용어를 나란히 둠(S13).
   sideA  위 줄 머리말(기본 「비유」)   sideB  아래 줄 머리말(기본 「실제」)
   L[3]{shop, firm, v, kind:'up'|'down'|'sum', s}  왼쪽 폭포(shop 비유 말, firm 표준 용어, v 값, s 보조 글)
   R[3]{shop, firm, v, kind, s}  오른쪽 폭포(둘째 막대 값이 첫째보다 크면 합이 음수로 내려가 갈색)
   zoomT  펼침 제목   formula  펼침 식 한 줄 */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  function fall(g0, items, X, W, base, sc, bw, delay) {
    var run = 0, prev = null;
    items.forEach(function (it, k) {
      var x = X + k * (W / items.length) + (W / items.length - bw) / 2, g = h.at(g0, delay + k * 350, { 'data-fx': 'grow' }), y0, y1, col;
      if (it.kind === 'up') { y0 = 0; y1 = it.v; run = it.v; col = C.main }
      else if (it.kind === 'down') { y0 = run - it.v; y1 = run; run -= it.v; col = C.cmp }
      else { y0 = Math.min(0, run); y1 = Math.max(0, run); col = run < 0 ? C.warn : C.g65 }
      var top = base - Math.max(y0, y1) * sc, hh = Math.abs(y1 - y0) * sc;
      E('rect', { x: x, y: top, width: bw, height: Math.max(hh, 3), fill: col }, g);
      if (prev) E('line', { x1: prev, x2: x, y1: base - (it.kind === 'down' ? y1 : (it.kind === 'sum' ? run : 0)) * sc, y2: base - (it.kind === 'down' ? y1 : run) * sc, stroke: C.axis, 'stroke-width': 1.5, 'stroke-dasharray': '4 4' }, g);
      prev = x + bw;
      var vv = it.kind === 'sum' ? run : it.v, lbl = (vv < 0 ? '−' : '') + h.nf(Math.abs(vv));
      T(g, x + bw / 2, (vv < 0 ? top + hh + 24 : top - 10), lbl, { 'text-anchor': 'middle', 'font-size': 20, 'font-weight': 800, fill: vv < 0 ? C.warn : C.ink });
      T(g, x + bw / 2, 18, it.shop, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.main });
      T(g, x + bw / 2, 460, it.firm, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.ink });
      if (it.s) T(g, x + bw / 2, 484, it.s, { 'text-anchor': 'middle', 'font-size': 16, fill: C.mute });
    });
  }
  ECOM.parts.xshop = function (bd, s, ctx) {
    var svg = ctx.svg(512), g = h.at(svg, 0, { 'data-fx': 'fade' }), base = 400;
    T(g, 0, 18, s.sideA || '비유', { 'font-size': 16, fill: C.mute }); T(g, 0, 460, s.sideB || '실제', { 'font-size': 16, fill: C.mute });
    E('line', { x1: 80, x2: 540, y1: base, y2: base, stroke: C.axis, 'stroke-width': 1.5 }, g);
    fall(svg, s.L, 80, 460, base, 330 / s.L[0].v, 96, 200);
    /* 펼침 선 */
    var gz = h.at(svg, 1400, { 'data-fx': 'fade' }), sx = 80 + 2 * (460 / 3) + (460 / 3 - 96) / 2 + 96, sy = base - s.L[0].v * 0 - (s.L[0].v - s.L[1].v) * 330 / s.L[0].v;
    E('path', { d: 'M' + (sx + 6) + ' ' + ((sy + base) / 2) + ' H612', stroke: C.g65, 'stroke-width': 3, 'stroke-dasharray': '6 5', fill: 'none' }, gz); h.tri(gz, 614, (sy + base) / 2, false, 7, C.g65, { transform: 'rotate(-90 614 ' + ((sy + base) / 2) + ')' });
    E('rect', { x: 620, y: 40, width: 548, height: 390, rx: 10, fill: C.paper }, gz);
    T(gz, 640, 70, s.zoomT, { 'font-size': 18, 'font-weight': 800, fill: C.dark });
    T(gz, 1148, 70, s.formula, { 'text-anchor': 'end', 'font-size': 16, 'font-weight': 700, fill: C.main });
    var rb = 300; E('line', { x1: 650, x2: 1140, y1: rb, y2: rb, stroke: C.axis, 'stroke-width': 1.5 }, gz);
    var gR = h.at(svg, 1700, {});
    fall(gR, s.R, 650, 490, rb, 190 / Math.max(s.R[0].v, s.R[1].v), 110, 1800);
  };
})();
