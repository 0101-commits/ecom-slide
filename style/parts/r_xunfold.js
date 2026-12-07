/* xunfold(정식 부품) — 한 줄 띠에서 풀어내리는 분해. 위 = 100% 한 줄 띠(앞 칸 안에 이름과 값), 작은 칸 묶음이 연한 사다리꼴로 아래로 내려와 장 폭 띠로 커짐(같은 색).
   아래 띠에서 견줄 두 칸만 괄호로 차이를 적음.
   items[{n, v, c:'kr|cn|tw|us|etc', sub}]  항목 8까지(c = 나라 색: kr 초록, cn 비교색, tw 옅은 초록, us 회색, etc 옅은 회색)
   open  풀어 볼 첫 칸 번호(그 앞 칸은 위 띠에 이름과 값)   openLabel  풀어 볼 묶음 이름   topTitle  위 띠 제목   unit, dec  값 단위와 소수 자리
   pair[a, b], pairText  견줄 두 항목 번호와 차이 글   legend[[이름, 나라 색]…]  범례 */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  var COL = { kr: C.main, cn: C.cmp, tw: C.g40, us: C.gray, etc: C.light };
  var INK = { kr: '#FFFFFF', cn: '#FFFFFF', tw: C.ink, us: C.ink, etc: C.sub };
  ECOM.parts.xunfold = function (bd, s, ctx) {
    var svg = ctx.svg(512), I = (s.items || []).slice(0, 8), W = 1168, tot = I.reduce(function (a, q) { return a + q.v }, 0), o = s.open || 1;
    var Y0 = 58, H0 = 74, Y1 = 236, H1 = 116, dec = s.dec == null ? 1 : s.dec;
    /* 위 띠 */
    var x = 0, X = [];
    I.forEach(function (q) { var w = W * q.v / tot; X.push([x, w]); x += w });
    var g0 = h.at(svg, 0, { 'data-fx': 'fade', 'data-ms': 500 });
    T(g0, 0, 36, s.topTitle || '', { 'font-size': 18, 'font-weight': 700, fill: C.ink });
    I.forEach(function (q, i) { var p = X[i];
      E('rect', { x: p[0], y: Y0, width: Math.max(1, p[1] - 2), height: H0, fill: COL[q.c] || C.light, 'data-tip': q.n + '|' + h.nf(q.v, dec) + (s.unit || '') }, g0);
      if (i < o) { T(g0, p[0] + 20, Y0 + 32, q.n, { 'font-size': 20, 'font-weight': 800, fill: INK[q.c] });
        T(g0, p[0] + 20, Y0 + 60, h.nf(q.v, dec) + (s.unit || ''), { 'font-size': 26, 'font-weight': 800, fill: INK[q.c] }) } });
    /* 풀어내릴 묶음 괄호 + 사다리꼴 */
    var ox = X[o][0], ow = W - ox, sub = I.slice(o), st = sub.reduce(function (a, q) { return a + q.v }, 0);
    var gb = h.at(svg, 700, { 'data-fx': 'fade', 'data-ms': 400 });
    E('path', { d: 'M' + (ox + 1) + ' ' + (Y0 - 8) + ' V' + (Y0 - 16) + ' H' + (W - 1) + ' V' + (Y0 - 8), fill: 'none', stroke: C.dark, 'stroke-width': 1.5 }, gb);
    T(gb, ox + ow / 2, Y0 - 24, (s.openLabel ? s.openLabel + ' ' : '') + h.nf(st, dec) + (s.unit || ''), { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.dark });
    E('path', { d: 'M' + ox + ' ' + (Y0 + H0) + ' L' + W + ' ' + (Y0 + H0) + ' L' + W + ' ' + Y1 + ' L0 ' + Y1 + ' Z', fill: C.g08, 'data-at': 900, 'data-fx': 'fade', 'data-ms': 500 }, svg);
    /* 아래 띠: 묶음을 장 폭으로 */
    var gx = 0, XB = [], g1 = h.at(svg, 1300, { 'data-fx': 'rise', 'data-ms': 420 });
    sub.forEach(function (q, i) { var w = W * q.v / st; XB.push([gx, w]);
      E('rect', { x: gx, y: Y1, width: w - 3, height: H1, fill: COL[q.c] || C.light, 'data-tip': q.n + '|' + h.nf(q.v, dec) + (s.unit || '') }, g1);
      T(g1, gx + 16, Y1 + 46, q.n, { 'font-size': 20, 'font-weight': 800, fill: INK[q.c] });
      T(g1, gx + 16, Y1 + 84, h.nf(q.v, dec) + (s.unit || ''), { 'font-size': 26, 'font-weight': 800, fill: INK[q.c] });
      if (q.sub) T(g1, gx + 16, Y1 + H1 + 26, q.sub, { 'font-size': 16, fill: C.mute });
      gx += w });
    /* 견줄 두 칸 괄호 */
    if (s.pair) { var a = XB[s.pair[0] - o], b = XB[s.pair[1] - o], gp = h.at(svg, 2000, { 'data-fx': 'fade' }), yb = Y1 + H1 + 44;
      var ax = a[0] + a[1] / 2, bx = b[0] + b[1] / 2;
      E('path', { d: 'M' + ax + ' ' + yb + ' V' + (yb + 14) + ' H' + bx + ' V' + yb, fill: 'none', stroke: C.dark, 'stroke-width': 1.5 }, gp);
      var pw = h.textW(s.pairText, 18, true) + 28, px = (ax + bx) / 2;
      E('rect', { x: px - pw / 2, y: yb + 24, width: pw, height: 32, rx: 16, fill: C.dark }, gp);
      T(gp, px, yb + 46, s.pairText, { 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 700, fill: '#FFFFFF' }) }
    /* 범례 */
    if (s.legend) { var lg = h.at(svg, 400, { 'data-fx': 'fade' }), lx = W, ly = 498;
      s.legend.slice().reverse().forEach(function (l) { var tw = h.textW(l[0], 16, false); lx -= tw; T(lg, lx, ly, l[0], { 'font-size': 16, fill: C.sub }); lx -= 22; E('rect', { x: lx, y: ly - 13, width: 16, height: 16, rx: 2, fill: COL[l[1]] }, lg); lx -= 18 }) }
  };
})();
