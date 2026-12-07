/* xhist(정식 부품) — 두 줄 내력 사슬 + 비교쌍 칩. 원인 사슬 마디마다 연도와 숫자 비교쌍을 박고, 다른 나라(주체) 내력으로 번지는 화살을 그림.
   위 줄 = 첫 줄 내력, 아래 줄 = 번진 줄 내력, 두 줄 사이 꺾인 화살 = 번짐, 아래 줄 끝 = 지금 사건(갈색 칸).
   lanes[2]{n, s, nodes[2~5]{y, t, pair, s, now}}  줄 이름 n, 보조 s, 마디(연도 y, 제목 t, 비교쌍 pair, 설명 s, now = 지금 사건)
   jump{from, to, t}  번짐 화살(윗줄 from번 마디 → 아랫줄 to번 마디, t = 화살 글) */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  function W(g, x, y, s, fs, mw, a, lh) { a = a || {}; lh = lh || 1.35; var L = h.wrap(s, fs, mw, +a['font-weight'] >= 700);
    T(g, x, y, L.join('\n'), Object.assign({ 'font-size': fs, lh: lh }, a)); return L.length * fs * lh }
  ECOM.parts.xhist = function (bd, s, ctx) {
    var svg = ctx.svg(512), LX = 120, LH = 236, NW = 196, GAP = 14, L = s.lanes;
    L.forEach(function (ln, li) {
      var y0 = li * (LH + 20), gl = h.at(svg, li * 2600, { 'data-fx': 'fade' }), dk = li === 1;
      E('rect', { x: 0, y: y0, width: 100, height: LH, rx: 8, fill: dk ? C.g08 : C.paper }, gl);
      T(gl, 50, y0 + LH / 2 - 4, ln.n, { 'text-anchor': 'middle', 'font-size': 20, 'font-weight': 800, fill: dk ? C.main : C.ink });
      T(gl, 50, y0 + LH / 2 + 22, ln.s || '', { 'text-anchor': 'middle', 'font-size': 16, fill: C.mute });
      var ly = y0 + 44;
      E('line', { x1: LX, x2: LX + ln.nodes.length * (NW + GAP) - GAP, y1: ly, y2: ly, stroke: dk ? C.g40 : C.gray, 'stroke-width': 3 }, gl);
      ln.nodes.forEach(function (nd, k) {
        var x = LX + k * (NW + GAP), g = h.at(svg, li * 2600 + 300 + k * 380, { 'data-fx': 'rise' }), now = nd.now;
        if (k) h.tri(g, x - 2, ly, false, 7, dk ? C.g40 : C.gray, { transform: 'rotate(-90 ' + (x - 2) + ' ' + ly + ')' });
        E('rect', { x: x, y: ly - 18, width: h.textW(nd.y, 18, true) + 20, height: 36, rx: 6, fill: now ? C.warn : (dk ? C.main : C.cmp) }, g);
        T(g, x + 10, ly + 7, nd.y, { 'font-size': 18, 'font-weight': 800, fill: '#FFFFFF' });
        if (now) E('rect', { x: x, y: ly + 30, width: NW, height: LH - 82, rx: 8, fill: C.warnsoft }, g);
        var ty = ly + 58, th = W(g, x + (now ? 12 : 0), ty, nd.t, 18, NW - (now ? 24 : 0), { 'font-weight': 700, fill: C.ink }, 1.3);
        var py = ty + th - 6;
        if (nd.pair) { var pw = Math.min(NW, h.textW(nd.pair, 18, true) + 20);
          E('rect', { x: x + (now ? 12 : 0), y: py, width: pw, height: 32, rx: 6, fill: now ? '#FFFFFF' : (dk ? C.g18 : C.g08) }, g);
          T(g, x + (now ? 12 : 0) + 10, py + 22, nd.pair, { 'font-size': 18, 'font-weight': 800, fill: C.dark }); py += 42 } else py += 6;
        if (nd.s) W(g, x + (now ? 12 : 0), py + 14, nd.s, 16, NW - (now ? 24 : 0), { fill: C.sub }, 1.35);
      });
    });
    /* 번짐 화살 */
    if (s.jump) { var J = s.jump, gj = h.at(svg, 2300, { 'data-fx': 'fade' });
      var x1 = LX + J.from * (NW + GAP) + NW / 2, x2 = LX + J.to * (NW + GAP) + 40, yA = LH - 8, yB = LH + 20 + 26, ym = LH + 10;
      E('path', { d: 'M' + x1 + ' ' + yA + ' V' + ym + ' H' + (x2 + 6) + ' Q' + x2 + ' ' + ym + ' ' + x2 + ' ' + (ym + 6) + ' V' + (yB - 6), fill: 'none', stroke: C.main, 'stroke-width': 3, 'stroke-dasharray': '8 6' }, gj);
      h.tri(gj, x2, yB - 4, false, 7, C.main, {});
      var tw = h.textW(J.t, 16, true) + 20, tx = (x1 + x2) / 2 - tw / 2;
      E('rect', { x: tx, y: ym - 15, width: tw, height: 30, rx: 15, fill: '#FFFFFF', stroke: C.main, 'stroke-width': 1.5 }, gj);
      T(gj, tx + tw / 2, ym + 6, J.t, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.main }) }
  };
})();
