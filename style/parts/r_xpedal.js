/* xpedal(정식 부품) — 비유 그림: 양발운전. 왼쪽 = 페달 둘(액셀, 브레이크), 페달마다 「비유 = 표준 용어」 이름표와 한 일, 오른쪽 = 브레이크에서 발을 못 떼는 까닭(막대 1~3 + 아래 칩).
   두 정책이 서로 반대로 작동함을 보임(S13). 헤드와 오른쪽 제목은 표준 용어.
   acc{t, s, s2, d, d2}  액셀 이름표 t, 위 설명 s와 s2(두 줄), 아래 d와 d2(상태 한 줄과 보조)   brk{t, s, s2, d, d2}  브레이크(같은 칸)   both  두 페달을 함께 밟는 이름 한 줄
   why  오른쪽 제목   unit  오른쪽 단위 줄   bars[2~3]{y, v, l, r}  막대(y 아래 이름, v 높이 비교 값, l 막대 위 글, r 아래 칩 글, 마지막 막대는 갈색)
   own  맨 아래 한 줄   becauseLabel  화살 글(기본 「까닭」) */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  function pedal(g, x, y, w, hh, col, on) { var d = on ? 14 : 0;
    E('rect', { x: x + 8, y: y + hh - 6, width: w - 16, height: 26, rx: 4, fill: C.gray }, g);
    E('path', { d: 'M' + x + ' ' + (y + d) + ' H' + (x + w) + ' L' + (x + w - 8) + ' ' + (y + hh) + ' H' + (x + 8) + ' Z', fill: col }, g);
    for (var i = 1; i < 5; i++) E('line', { x1: x + 16, x2: x + w - 16, y1: y + d + i * (hh - d) / 5, y2: y + d + i * (hh - d) / 5, stroke: '#FFFFFF', 'stroke-width': 1.5, opacity: .5 }, g) }
  ECOM.parts.xpedal = function (bd, s, ctx) {
    var svg = ctx.svg(512), g = h.at(svg, 0, { 'data-fx': 'fade', 'data-ok': 1 });
    E('rect', { x: 0, y: 330, width: 560, height: 20, rx: 4, fill: C.light }, g);
    pedal(g, 90, 150, 120, 180, C.main, true); pedal(g, 330, 120, 160, 210, C.warn, true);
    [[s.acc, 150, C.main], [s.brk, 410, C.warn]].forEach(function (p, i) { var gi = h.at(svg, 300 + i * 500, { 'data-fx': 'rise' }), cx = p[1];
      E('rect', { x: cx - 120, y: 16, width: 240, height: 34, rx: 17, fill: p[2] }, gi);
      T(gi, cx, 39, p[0].t, { 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 800, fill: '#FFFFFF' });
      T(gi, cx, 76, p[0].s, { 'text-anchor': 'middle', 'font-size': 16, fill: C.sub });
      T(gi, cx, 98, p[0].s2 || '', { 'text-anchor': 'middle', 'font-size': 16, fill: C.sub });
      T(gi, cx, 384, p[0].d, { 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 800, fill: p[2] });
      T(gi, cx, 410, p[0].d2 || '', { 'text-anchor': 'middle', 'font-size': 16, fill: C.mute }) });
    T(g, 280, 470, s.both, { 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 700, fill: C.ink });
    /* 까닭 화살 */
    var ga = h.at(svg, 1300, { 'data-fx': 'fade' });
    E('path', { d: 'M520 230 H636', stroke: C.warn, 'stroke-width': 3 }, ga); h.tri(ga, 640, 230, false, 8, C.warn, { transform: 'rotate(-90 640 230)' });
    T(ga, 580, 216, s.becauseLabel || '까닭', { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.warn });
    /* 오른쪽 판 */
    var RX = 660, RW = 508, gr = h.at(svg, 1500, { 'data-fx': 'rise' });
    E('rect', { x: RX, y: 0, width: RW, height: 500, rx: 10, fill: C.paper }, gr);
    T(gr, RX + 22, 36, s.why, { 'font-size': 20, 'font-weight': 800, fill: C.ink });
    T(gr, RX + 22, 62, s.unit, { 'font-size': 16, fill: C.mute });
    var B = s.bars, mx = Math.max.apply(null, B.map(function (b) { return b.v })), base = 360, bw = 96;
    B.forEach(function (b, k) { var x = RX + 40 + k * 156, hh = Math.max(4, 230 * b.v / mx), gb = h.at(svg, 1800 + k * 300, { 'data-fx': 'grow' });
      E('rect', { x: x, y: base - hh, width: bw, height: hh, fill: k === B.length - 1 ? C.warn : C.gray }, gb);
      T(gb, x + bw / 2, base - hh - 12, b.l, { 'text-anchor': 'middle', 'font-size': 20, 'font-weight': 800, fill: k === B.length - 1 ? C.warn : C.ink });
      T(gb, x + bw / 2, base + 26, b.y, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.sub });
      var cw = h.textW(b.r, 16, true) + 20; E('rect', { x: x + bw / 2 - cw / 2, y: base + 40, width: cw, height: 26, rx: 13, fill: '#FFFFFF', stroke: C.axis, 'stroke-width': 1.5 }, gb);
      T(gb, x + bw / 2, base + 58, b.r, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.sub }) });
    E('line', { x1: RX + 22, x2: RX + RW - 22, y1: base, y2: base, stroke: C.axis, 'stroke-width': 1.5 }, gr);
    T(gr, RX + 22, 480, s.own, { 'font-size': 16, fill: C.sub });
  };
})();
