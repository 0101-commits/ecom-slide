/* xask(정식 부품) — 예상 반론 문답 판. 청자가 「왜 X가 아니라 Y인가」를 물을 만한 판단 근처에 둔다(1권 S16).
   위 = 청자가 물을 물음, 가운데 = 두 후보를 같은 잣대로 견줌(영역 둘), 아래 진한 띠 = 답 한 문장. 빈 후보는 점선 빈 칸으로 「없음」을 그림.
   q  물음 한 줄   qTag  물음 머리말(기본 「예상 물음」)   a  답 한 문장   aTag  답 머리말(기본 「답」)
   sides[2]{t, s, tone:'off'|'hit', rows[1~3]{n, s, none}, res}  후보 둘(hit = 답이 가리키는 쪽, 갈색), rows[].none = 점선 빈 칸, res = 결과 알약 */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  function pill(g, x, y, s, bg, fg, fs) { fs = fs || 16; var w = h.textW(s, fs, true) + 24;
    E('rect', { x: x, y: y, width: w, height: fs + 12, rx: (fs + 12) / 2, fill: bg }, g);
    T(g, x + w / 2, y + fs + 1, s, { 'text-anchor': 'middle', 'font-size': fs, 'font-weight': 700, fill: fg }); return w }
  ECOM.parts.xask = function (bd, s, ctx) {
    var svg = ctx.svg(512);
    /* 물음 */
    var gq = h.at(svg, 0, { 'data-fx': 'fade' });
    E('rect', { x: 0, y: 0, width: 1168, height: 76, rx: 10, fill: '#FFFFFF', stroke: C.ink, 'stroke-width': 1.5 }, gq);
    pill(gq, 20, 22, s.qTag || '예상 물음', C.ink, '#FFFFFF', 16);
    T(gq, Math.max(140, 20 + h.textW(s.qTag || '예상 물음', 16, true) + 24 + 18), 47, s.q, { 'font-size': 26, 'font-weight': 800, fill: C.ink });
    /* 두 영역 */
    var AW = 556, GAP = 56, AY = 104, AH = 250;
    s.sides.forEach(function (sd, i) {
      var x = i * (AW + GAP), hit = sd.tone === 'hit', g = h.at(svg, 500 + i * 500, { 'data-fx': 'rise', 'data-ms': 420 });
      E('rect', { x: x, y: AY, width: AW, height: AH, rx: 10, fill: hit ? C.warnsoft : C.paper }, g);
      T(g, x + 24, AY + 38, sd.t, { 'font-size': 20, 'font-weight': 800, fill: hit ? C.warn : C.ink });
      T(g, x + AW - 24, AY + 38, sd.s, { 'text-anchor': 'end', 'font-size': 16, fill: C.mute });
      sd.rows.forEach(function (r, k) {
        var ry = AY + 62 + k * 58;
        if (r.none) { E('rect', { x: x + 24, y: ry, width: AW - 48, height: 48, rx: 6, fill: 'none', stroke: C.axis, 'stroke-width': 1.5, 'stroke-dasharray': '6 5' }, g);
          T(g, x + 44, ry + 31, r.n, { 'font-size': 18, 'font-weight': 700, fill: C.mute }); T(g, x + AW - 44, ry + 31, r.s, { 'text-anchor': 'end', 'font-size': 18, 'font-weight': 700, fill: C.mute }); return }
        E('rect', { x: x + 24, y: ry, width: AW - 48, height: 48, rx: 6, fill: '#FFFFFF' }, g);
        E('rect', { x: x + 24, y: ry, width: 5, height: 48, fill: hit ? C.warn : C.axis }, g);
        T(g, x + 44, ry + 31, r.n, { 'font-size': 18, 'font-weight': 700, fill: C.ink });
        T(g, x + AW - 44, ry + 31, r.s, { 'text-anchor': 'end', 'font-size': 16, fill: C.sub });
      });
      /* 결과 칸 */
      var gr = h.at(svg, 1600 + i * 300, { 'data-fx': 'pop' }), ry2 = AY + AH + 18, rw = h.textW(sd.res, 18, true) + 40;
      E('path', { d: 'M' + (x + AW / 2) + ' ' + (AY + AH) + ' V' + (ry2 + 2), stroke: hit ? C.warn : C.axis, 'stroke-width': 3 }, gr);
      E('rect', { x: x + AW / 2 - rw / 2, y: ry2, width: rw, height: 40, rx: 20, fill: hit ? C.warn : '#FFFFFF', stroke: hit ? C.warn : C.axis, 'stroke-width': 1.5 }, gr);
      T(gr, x + AW / 2, ry2 + 27, sd.res, { 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 700, fill: hit ? '#FFFFFF' : C.sub });
    });
    /* 가운데 대결 글자 */
    var gv = h.at(svg, 1400, { 'data-fx': 'pop' }), vx = AW + GAP / 2;
    E('circle', { cx: vx, cy: AY + AH / 2, r: 24, fill: '#FFFFFF', stroke: C.axis, 'stroke-width': 1.5 }, gv);
    T(gv, vx, AY + AH / 2 + 7, 'vs', { 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 800, fill: C.mute });
    /* 답 */
    var ga = h.at(svg, 2400, { 'data-fx': 'rise' });
    E('rect', { x: 0, y: 452, width: 1168, height: 56, rx: 8, fill: C.dark }, ga);
    pill(ga, 18, 466, s.aTag || '답', C.main, '#FFFFFF', 16);
    T(ga, Math.max(84, 18 + h.textW(s.aTag || '답', 16, true) + 24 + 14), 487, s.a, { 'font-size': 20, 'font-weight': 700, fill: '#FFFFFF' });
  };
})();
