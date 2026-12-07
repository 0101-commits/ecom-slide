/* xspice(정식 부품) — 비유 그림: 매운맛 단계. 위 띠 = 같은 계열 제도 셋을 맵기 순서로, 가운데 = 단계마다 계단(고추 수, 시점, 적용률, 줄어듦), 오른쪽 = 한 사람 예시 막대 둘.
   강도가 단계로 오르는 규제나 제도를 보임(S13). 이름표 글과 헤드는 표준 용어, 비유(맵기)는 그림으로만.
   taste[3]{n, t, lv}  제도 셋(n 이름, t 한 줄 풀이, lv 고추 수 1~3, 마지막은 갈색)   steps[3]{d, rate, cut, s}  단계(d 시점과 범위, rate 적용률 값, cut 줄어듦 값, s 보조 글은 2, 3단계만 그림, 1단계 칸은 낮아서)
   rateLabel  기본 「적용률」   cutLabel  기본 「한도 약」   ex{t, s, unit, a{l, v}, b{l, v}}  예시 막대 둘(unit 기본 「억 원」, v 값, b 가 갈색, 높이는 a 기준) */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  function chili(g, x, y, col) { E('path', { d: 'M' + x + ' ' + y + ' q14 -2 22 10 q8 14 -2 30 q-6 -16 -20 -26 z', fill: col }, g);
    E('path', { d: 'M' + (x + 2) + ' ' + (y + 1) + ' q-4 -8 2 -12', stroke: C.main, 'stroke-width': 3, fill: 'none', 'stroke-linecap': 'round' }, g) }
  ECOM.parts.xspice = function (bd, s, ctx) {
    var svg = ctx.svg(512), g = h.at(svg, 0, { 'data-fx': 'fade', 'data-ok': 1 });
    /* 위 띠: 맛 셋 */
    var tw = 300;
    s.taste.forEach(function (t, i) { var x = i * (tw + 12), on = i === 2;
      E('rect', { x: x, y: 0, width: tw, height: 64, rx: 8, fill: on ? C.warnsoft : C.paper }, g);
      T(g, x + 16, 28, t.n, { 'font-size': 18, 'font-weight': 800, fill: on ? C.warn : C.ink });
      T(g, x + 16, 52, t.t, { 'font-size': 16, fill: C.sub });
      for (var k = 0; k < t.lv; k++) chili(g, x + tw - 34 - k * 26, 18, on ? C.warn : C.g65) });
    /* 계단 */
    var X0 = 0, SW = 230, base = 470, gs = h.at(svg, 400, {});
    s.steps.forEach(function (st, i) { var x = X0 + i * (SW + 12), hh = 150 + i * 70, gi = h.at(svg, 600 + i * 450, { 'data-fx': 'rise' }), last = i === s.steps.length - 1;
      E('rect', { x: x, y: base - hh, width: SW, height: hh, rx: 6, fill: last ? C.warn : (i ? C.g65 : C.g40) }, gi);
      T(gi, x + 16, base - hh + 30, (i + 1) + '단계', { 'font-size': 20, 'font-weight': 800, fill: '#FFFFFF' });
      T(gi, x + 16, base - hh + 54, st.d, { 'font-size': 16, fill: '#FFFFFF' });
      for (var k = 0; k <= i; k++) chili(gi, x + SW - 34 - k * 26, base - 104, '#FFFFFF');
      T(gi, x + 16, base - 64, (s.rateLabel || '적용률') + ' ' + st.rate, { 'font-size': 18, 'font-weight': 700, fill: '#FFFFFF' });
      T(gi, x + 16, base - 22, (s.cutLabel || '한도 약') + ' ' + st.cut, { 'font-size': 26, 'font-weight': 800, fill: '#FFFFFF' });
      if (st.s && i > 0) T(gi, x + 16, base - hh + 84, st.s, { 'font-size': 16, fill: '#FFFFFF' }) });
    /* 오른쪽 예시 */
    var E0 = s.ex, RX = 760, RW = 408, ge = h.at(svg, 2200, { 'data-fx': 'rise' });
    E('rect', { x: RX, y: 90, width: RW, height: 380, rx: 10, fill: C.paper }, ge);
    T(ge, RX + 22, 124, E0.t, { 'font-size': 18, 'font-weight': 800, fill: C.ink });
    T(ge, RX + 22, 150, E0.s, { 'font-size': 16, fill: C.mute });
    var bb = 410, mx = E0.a.v, bw = 110;
    [E0.a, E0.b].forEach(function (b, k) { var x = RX + 60 + k * 170, hh = 200 * b.v / mx, gk = h.at(svg, 2500 + k * 400, { 'data-fx': 'grow' });
      E('rect', { x: x, y: bb - hh, width: bw, height: hh, fill: k ? C.warn : C.g40 }, gk);
      T(gk, x + bw / 2, bb - hh - 12, b.v + (E0.unit || '억 원'), { 'text-anchor': 'middle', 'font-size': 26, 'font-weight': 800, fill: k ? C.warn : C.dark });
      T(gk, x + bw / 2, bb + 26, b.l, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.sub }) });
    E('line', { x1: RX + 30, x2: RX + RW - 30, y1: bb, y2: bb, stroke: C.axis, 'stroke-width': 1.5 }, ge);
  };
})();
