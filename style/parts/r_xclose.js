/* xclose(정식 부품) — 닫기 판: 사실 → 판단 → 조건 전망. 사실과 판단을 한 장에 섞지 않고 점선 경계로 나눔(1권 S15).
   왼쪽 = 범위를 넓혀 확인한 사실(작은 원 → 큰 원, 2~3줄), 가운데 = 판단 한 문장 + 추정 꼬리표 + 까닭, 오른쪽 = 「만약 → 그러면」 조건 전망(1~2쌍).
   화면 고정 말 = 「사실, 판단, 까닭, 만약, 그러면」(이 틀의 뜻을 정하는 말).
   facts{t, rows[2~3]{n, s, v}}  확인한 사실(n 이름, s 설명, v 값 알약)
   judge{t, why, tag}  판단 문장, 까닭, 꼬리표(예 「추정」)   ifs{t, rows[1~2]{c, r}}  조건 전망(c 만약, r 그러면) */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  function W(g, x, y, s, fs, mw, a, lh) { a = a || {}; lh = lh || 1.35; var L = h.wrap(s, fs, mw, +a['font-weight'] >= 700);
    T(g, x, y, L.join('\n'), Object.assign({ 'font-size': fs, lh: lh }, a)); return L.length * fs * lh }
  function pill(g, x, y, s, bg, fg, fs, line) { fs = fs || 16; var w = h.textW(s, fs, true) + 24;
    E('rect', { x: x, y: y, width: w, height: fs + 12, rx: (fs + 12) / 2, fill: line ? '#FFFFFF' : bg, stroke: line ? bg : 'none', 'stroke-width': 1.5 }, g);
    T(g, x + w / 2, y + fs + 1, s, { 'text-anchor': 'middle', 'font-size': fs, 'font-weight': 700, fill: line ? bg : fg }); return w }
  ECOM.parts.xclose = function (bd, s, ctx) {
    var svg = ctx.svg(512), F = s.facts, FX = 0, FW = 400, BX = 440, JX = 480, JW = 300, IX = 820, IW = 348;
    /* 사실: 범위 넓혀 봄 */
    var gf = h.at(svg, 0, { 'data-fx': 'fade' });
    T(gf, FX, 22, F.t, { 'font-size': 18, 'font-weight': 800, fill: C.mute });
    E('line', { x1: FX + 26, x2: FX + 26, y1: 70, y2: 70 + (F.rows.length - 1) * 132, stroke: C.gray, 'stroke-width': 3 }, gf);
    F.rows.forEach(function (r, k) {
      var y = 70 + k * 132, g = h.at(svg, 300 + k * 350, { 'data-fx': 'rise' }), rr = 10 + k * 5;
      E('circle', { cx: FX + 26, cy: y, r: rr, fill: '#FFFFFF', stroke: C.cmp, 'stroke-width': 3 }, g);
      T(g, FX + 64, y + 7, r.n, { 'font-size': 20, 'font-weight': 800, fill: C.ink });
      var vw = h.textW(r.v, 16, true) + 24; pill(g, FX + FW - vw, y - 14, r.v, C.cmp, '#FFFFFF', 16);
      W(g, FX + 64, y + 36, r.s, 16, FW - 64, { fill: C.sub }, 1.4);
    });
    /* 경계 */
    var gb = h.at(svg, 1400, { 'data-fx': 'fade' });
    E('line', { x1: BX, x2: BX, y1: 0, y2: 500, stroke: C.axis, 'stroke-width': 1.5, 'stroke-dasharray': '6 6' }, gb);
    T(gb, BX - 10, 500, '사실', { 'text-anchor': 'end', 'font-size': 16, 'font-weight': 700, fill: C.mute });
    T(gb, BX + 10, 500, '판단', { 'text-anchor': 'start', 'font-size': 16, 'font-weight': 700, fill: C.main });
    h.tri(gb, BX + 2, 492, false, 6, C.axis, { transform: 'rotate(-90 ' + (BX + 2) + ' 492)' });
    /* 판단 */
    var J = s.judge, gj = h.at(svg, 1700, { 'data-fx': 'rise', 'data-ms': 420 });
    E('rect', { x: JX, y: 40, width: JW, height: 400, rx: 10, fill: C.g08 }, gj);
    E('rect', { x: JX, y: 40, width: JW, height: 6, fill: C.main }, gj);
    T(gj, JX + 24, 84, '판단', { 'font-size': 18, 'font-weight': 800, fill: C.main });
    pill(gj, JX + JW - 24 - (h.textW(J.tag, 16, true) + 24), 62, J.tag, C.warn, '#FFFFFF', 16, true);
    var jh = W(gj, JX + 24, 132, J.t, 26, JW - 48, { 'font-weight': 800, fill: C.ink }, 1.32);
    E('line', { x1: JX + 24, x2: JX + JW - 24, y1: 132 + jh, y2: 132 + jh, stroke: C.g40, 'stroke-width': 1.5 }, gj);
    T(gj, JX + 24, 132 + jh + 30, '까닭', { 'font-size': 16, 'font-weight': 700, fill: C.main });
    W(gj, JX + 24, 132 + jh + 56, J.why, 16, JW - 48, { fill: C.sub }, 1.4);
    /* 사실 → 판단 화살 */
    var ga = h.at(svg, 1600, { 'data-fx': 'fade' });
    E('path', { d: 'M' + (FW + 8) + ' 240 H' + (JX - 10), stroke: C.cmp, 'stroke-width': 3 }, ga);
    h.tri(ga, JX - 8, 240, false, 8, C.cmp, { transform: 'rotate(-90 ' + (JX - 8) + ' 240)' });
    /* 조건 전망 */
    var I = s.ifs, gi = h.at(svg, 2300, { 'data-fx': 'fade' });
    T(gi, IX, 22, I.t, { 'font-size': 18, 'font-weight': 800, fill: C.mute });
    E('path', { d: 'M' + (JX + JW + 8) + ' 240 H' + (IX - 10), stroke: C.main, 'stroke-width': 3 }, gi);
    h.tri(gi, IX - 8, 240, false, 8, C.main, { transform: 'rotate(-90 ' + (IX - 8) + ' 240)' });
    I.rows.forEach(function (r, k) {
      var y = 50 + k * 200, g = h.at(svg, 2600 + k * 400, { 'data-fx': 'rise' });
      E('rect', { x: IX, y: y, width: IW, height: 74, rx: 8, fill: '#FFFFFF', stroke: C.axis, 'stroke-width': 1.5 }, g);
      pill(g, IX + 16, y + 21, '만약', C.cmp, '#FFFFFF', 16);
      W(g, IX + 92, y + 32, r.c, 18, IW - 108, { 'font-weight': 700, fill: C.ink }, 1.3);
      E('path', { d: 'M' + (IX + 40) + ' ' + (y + 74) + ' V' + (y + 100), stroke: C.main, 'stroke-width': 3 }, g);
      h.tri(g, IX + 40, y + 102, false, 7, C.main, {});
      E('rect', { x: IX, y: y + 106, width: IW, height: 74, rx: 8, fill: C.main }, g);
      pill(g, IX + 16, y + 127, '그러면', '#FFFFFF', C.main, 16);
      W(g, IX + 106, y + 138, r.r, 18, IW - 122, { 'font-weight': 700, fill: '#FFFFFF' }, 1.3);
    });
  };
})();
