/* xbook(정식 부품) — 비유 그림: 한 사람의 가계부. 큰 살림(나라, 회사)을 연봉 받는 한 사람으로 줄여 그림: 위 = 수입 막대와 지출 막대(지출 안 이자 몫, 넘친 부분 = 적자),
   아래 왼쪽 = 대출 잔액 덩어리 + 금리 전후, 아래 가운데 = 통장과 통장에서 대출로 가는 화살, 아래 오른쪽 = 그 뒤 일.
   막대와 덩어리마다 회색 꼬리표 = 실제 값. 이름표는 「비유 = 표준 용어」 꼴(S13), 헤드는 표준 용어. 줄여 셈하는 비율은 scale 에 밝힘.
   scale  줄여 셈한 방식 한 줄   unit  막대 값 단위(기본 「만 원」)   gapT  넘친 칸 이름(기본 「적자」)
   inc{v, t, real, l}  수입(v 값, t 이름표, real 실제 값 꼬리표, l 줄 이름 기본 「수입」)   out{v, t, real, l, int, intT}  지출(int = 지출 안 이자 몫 값, intT = 그 글)
   debt{t, v, vs, add, r0, r1, real, rateLabel}  대출 덩어리(v 큰 글, vs 설명, add 늘어나는 칸 글, r0 → r1 금리 전후, rateLabel 기본 「대출 금리」)
   bank{t, v, real, card}  통장(card 통장 윗줄 글 기본 「통장」)   move{t, then[2~3]}  통장에서 대출로 가는 일 이름과 그 뒤 줄   thenLabel  그 뒤 칸 제목(기본 「그 뒤」) */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  function real(g, x, y, s, anchor) { var w = h.textW(s, 16) + 20, x0 = anchor === 'end' ? x - w : x;
    E('rect', { x: x0, y: y, width: w, height: 26, rx: 13, fill: C.paper }, g); T(g, x0 + w / 2, y + 18, s, { 'text-anchor': 'middle', 'font-size': 16, fill: C.mute }); return w }
  ECOM.parts.xbook = function (bd, s, ctx) {
    var svg = ctx.svg(512), X0 = 150, SC = 700 / s.out.v, BH = 44;
    var g = h.at(svg, 0, { 'data-fx': 'fade' });
    T(g, 0, 22, s.scale, { 'font-size': 16, fill: C.mute });
    [[s.inc.l || '수입', s.inc, 52], [s.out.l || '지출', s.out, 118]].forEach(function (r, i) {
      var y = r[2], v = r[1].v, gi = h.at(svg, 200 + i * 400, { 'data-fx': 'grow' });
      T(gi, 0, y + 30, r[0], { 'font-size': 20, 'font-weight': 800, fill: C.ink });
      T(gi, 52, y + 30, r[1].t, { 'font-size': 16, fill: C.sub });
      if (i === 0) E('rect', { x: X0, y: y, width: v * SC, height: BH, fill: C.main }, gi);
      else { var iw = s.out.int * SC; E('rect', { x: X0, y: y, width: v * SC - iw, height: BH, fill: C.g40 }, gi); E('rect', { x: X0 + v * SC - iw, y: y, width: iw, height: BH, fill: C.cmp }, gi);
        T(gi, X0 + v * SC - iw / 2, y + 29, s.out.intT, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: '#FFFFFF' }) }
      if (i) T(gi, X0 + v * SC + 12, y + 30, h.nf(v) + (s.unit || '만 원'), { 'font-size': 26, 'font-weight': 800, fill: C.ink }); else T(gi, X0 + v * SC - 12, y + 31, h.nf(v) + (s.unit || '만 원'), { 'text-anchor': 'end', 'font-size': 26, 'font-weight': 800, fill: '#FFFFFF' });
      real(gi, i ? X0 + v * SC + 150 : X0 + s.out.v * SC + 12, y + 9, r[1].real);
    });
    /* 적자 칸 */
    var ga = h.at(svg, 1000, { 'data-fx': 'fade' }), xa = X0 + s.inc.v * SC, xb = X0 + s.out.v * SC;
    E('rect', { x: xa, y: 52, width: xb - xa, height: BH, fill: C.warnsoft, stroke: C.warn, 'stroke-width': 1.5, 'stroke-dasharray': '6 5' }, ga);
    T(ga, (xa + xb) / 2, 81, (s.gapT || '적자') + ' ' + h.nf(s.out.v - s.inc.v) + (s.unit || '만 원'), { 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 800, fill: C.warn });
    E('line', { x1: 0, x2: 1168, y1: 196, y2: 196, stroke: C.line, 'stroke-width': 1.5 }, ga);
    /* 대출 잔액 */
    var D = s.debt, gd = h.at(svg, 1400, { 'data-fx': 'rise' });
    T(gd, 0, 236, D.t, { 'font-size': 20, 'font-weight': 800, fill: C.ink });
    E('rect', { x: 0, y: 256, width: 300, height: 170, rx: 8, fill: C.cmp }, gd);
    T(gd, 150, 336, D.v, { 'text-anchor': 'middle', 'font-size': 52, 'font-weight': 800, fill: '#FFFFFF' });
    T(gd, 150, 372, D.vs, { 'text-anchor': 'middle', 'font-size': 16, fill: '#FFFFFF' });
    E('rect', { x: 300, y: 256, width: 60, height: 170, rx: 0, fill: C.warnsoft, stroke: C.warn, 'stroke-width': 1.5, 'stroke-dasharray': '6 5' }, gd);
    T(gd, 330, 346, D.add, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.warn });
    T(gd, 0, 458, D.rateLabel || '대출 금리', { 'font-size': 16, fill: C.mute });
    T(gd, 80, 458, D.r0 + ' → ', { 'font-size': 18, 'font-weight': 700, fill: C.sub });
    T(gd, 80 + h.textW(D.r0 + ' → ', 18, true), 458, D.r1, { 'font-size': 18, 'font-weight': 800, fill: C.warn });
    real(gd, 0, 474, D.real);
    /* 통장 → 대출 */
    var B = s.bank, BX = 560, gk = h.at(svg, 2000, { 'data-fx': 'rise' });
    T(gk, BX, 236, B.t, { 'font-size': 20, 'font-weight': 800, fill: C.ink });
    E('rect', { x: BX, y: 256, width: 220, height: 120, rx: 10, fill: '#FFFFFF', stroke: C.main, 'stroke-width': 3 }, gk);
    E('rect', { x: BX + 1.5, y: 257.5, width: 217, height: 30, fill: C.main }, gk);
    T(gk, BX + 16, 277, B.card || '통장', { 'font-size': 16, 'font-weight': 700, fill: '#FFFFFF' });
    T(gk, BX + 110, 342, B.v, { 'text-anchor': 'middle', 'font-size': 36, 'font-weight': 800, fill: C.main });
    real(gk, BX, 388, B.real);
    var gm = h.at(svg, 2400, { 'data-fx': 'fade' });
    E('path', { d: 'M' + BX + ' 316 H' + 382, stroke: C.main, 'stroke-width': 3, 'stroke-dasharray': '8 6' }, gm);
    h.tri(gm, 378, 316, false, 8, C.main, { transform: 'rotate(90 378 316)' });
    T(gm, 470, 304, s.move.t, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.main });
    /* 그 뒤 */
    var gt = h.at(svg, 2800, { 'data-fx': 'rise' }), TX = 840, TW = 328;
    E('rect', { x: TX, y: 220, width: TW, height: 230, rx: 10, fill: C.warnsoft }, gt);
    T(gt, TX + 20, 254, s.thenLabel || '그 뒤', { 'font-size': 18, 'font-weight': 800, fill: C.warn });
    s.move.then.forEach(function (t, i) { var L = h.wrap(t, 16, TW - 56); T(gt, TX + 20, 290 + i * 54, (i + 1) + '', { 'font-size': 16, 'font-weight': 800, fill: C.warn });
      T(gt, TX + 40, 290 + i * 54, L.join('\n'), { 'font-size': 16, fill: C.ink, lh: 1.35 }) });
  };
})();
