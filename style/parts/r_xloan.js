/* xloan(정식 부품) — 비유 그림: 집 대출로 본 기한의 이익. 위 줄 = 비유(만기 띠, 띠를 끊는 사유 1~2개), 가운데 = 「같은 구조」 이음 글, 아래 줄 = 실제(눈금 위 두 시점, 한도선, 넘으면 상실 구간, 연쇄 조항 사슬).
   비유 줄과 실제 줄을 같은 구조로 잇는 장(S13). 비유 이름과 표준 용어는 「비유 = 표준 용어」 꼴로 home.right 에.
   home{t, s, right, years, unit, cuts[1~2]{at, t, s, s2}}  비유 줄(t, s = 줄 이름과 보조, right = 띠 위 글, years = 띠 길이 기본 30, unit 기본 「년」, at = 띠 위치 0~1)
   link  이음 글(예 「회사채도 같은 구조」)
   firm{t, s, max, step, unit, limit, limitT, over, pts[2]{v, l, t}}  실제 줄(눈금 0~max, step 눈금 간격 기본 100, unit 기본 「%」, limit 한도 값, over = 넘는 구간 글, pts = 두 시점)
   pts 의 점이 눈금 값 근처이면 아래 날짜 글이 눈금 숫자와 겹쳐 화면 점검에 걸리므로 눈금 간격(step)을 바꿈.
   chain[2~3]  넘으면 일어나는 일 사슬(마지막 칸은 갈색)   chainLabel  기본 「넘으면」   fix  푸는 길 한 줄   fixLabel  기본 「풀 길」 */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  function lane(g, y, hgt, t, s, dk) { E('rect', { x: 0, y: y, width: 120, height: hgt, rx: 8, fill: dk ? C.g08 : C.paper }, g);
    T(g, 60, y + hgt / 2 - 4, t, { 'text-anchor': 'middle', 'font-size': 20, 'font-weight': 800, fill: dk ? C.main : C.ink });
    T(g, 60, y + hgt / 2 + 22, s, { 'text-anchor': 'middle', 'font-size': 16, fill: C.mute }) }
  ECOM.parts.xloan = function (bd, s, ctx) {
    var svg = ctx.svg(512), X0 = 160, X1 = 1140, H = s.home, g = h.at(svg, 0, { 'data-fx': 'fade' });
    lane(g, 0, 196, H.t || '비유', H.s || '', false);
    T(g, X0, 26, H.right, { 'font-size': 18, 'font-weight': 700, fill: C.ink });
    E('rect', { x: X0, y: 44, width: X1 - X0, height: 36, rx: 4, fill: C.g40 }, g);
    for (var i = 0; i <= 3; i++) { var x = X0 + (X1 - X0) * i / 3; T(g, x, 102, Math.round((H.years || 30) * i / 3) + (H.unit || '년'), { 'text-anchor': i === 3 ? 'end' : (i ? 'middle' : 'start'), 'font-size': 16, fill: C.mute }) }
    H.cuts.forEach(function (c, k) { var x = X0 + (X1 - X0) * c.at, gc = h.at(svg, 500 + k * 500, { 'data-fx': 'pop' });
      E('rect', { x: x - 5, y: 38, width: 10, height: 48, fill: '#FFFFFF' }, gc);
      E('path', { d: 'M' + (x - 12) + ' 34 L' + (x + 12) + ' 90 M' + (x + 12) + ' 34 L' + (x - 12) + ' 90', stroke: C.warn, 'stroke-width': 3, 'stroke-linecap': 'round' }, gc);
      T(gc, x - 120, 136, c.t, { 'font-size': 18, 'font-weight': 800, fill: C.warn });
      T(gc, x - 120, 162, c.s, { 'font-size': 16, fill: C.sub }); T(gc, x - 120, 184, c.s2 || '', { 'font-size': 16, fill: C.sub }) });
    /* 같은 구조 */
    var gl = h.at(svg, 1400, { 'data-fx': 'fade' }), lw = h.textW(s.link, 16, true) + 28;
    E('path', { d: 'M60 196 V236', stroke: C.main, 'stroke-width': 3, 'stroke-dasharray': '6 5' }, gl);
    E('rect', { x: 140, y: 202, width: lw, height: 28, rx: 14, fill: '#FFFFFF', stroke: C.main, 'stroke-width': 1.5 }, gl);
    T(gl, 140 + lw / 2, 221, s.link, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.main });
    /* 회사채: 부채비율 눈금 */
    var F = s.firm, gf = h.at(svg, 1700, { 'data-fx': 'fade' }), Y = 300, sx = function (v) { return X0 + (X1 - X0) * v / F.max };
    lane(gf, 240, 268, F.t, F.s, true);
    var lx = sx(F.limit);
    E('rect', { x: lx, y: Y - 34, width: X1 - lx, height: 68, fill: C.warnsoft }, gf);
    T(gf, (lx + X1) / 2, Y - 12, F.over, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.warn });
    E('line', { x1: X0, x2: X1, y1: Y, y2: Y, stroke: C.axis, 'stroke-width': 3 }, gf);
    [0, 1, 2, 3, 4, 5].map(function (i) { return i * (F.step || 100) }).forEach(function (v) { if (v > F.max) return; T(gf, sx(v), Y + 56, v + (F.unit || '%'), { 'text-anchor': 'middle', 'font-size': 16, fill: C.mute });
      E('line', { x1: sx(v), x2: sx(v), y1: Y - 6, y2: Y + 6, stroke: C.axis, 'stroke-width': 1.5 }, gf) });
    E('line', { x1: lx, x2: lx, y1: Y - 60, y2: Y + 34, stroke: C.warn, 'stroke-width': 3 }, gf);
    T(gf, lx + 10, Y - 44, F.limitT, { 'text-anchor': 'start', 'font-size': 16, 'font-weight': 700, fill: C.warn });
    F.pts.forEach(function (p, k) { var x = sx(p.v), gp = h.at(svg, 2100 + k * 500, { 'data-fx': 'pop' });
      E('circle', { cx: x, cy: Y, r: 11, fill: k ? C.dark : C.g65, stroke: '#FFFFFF', 'stroke-width': 3 }, gp);
      T(gp, x, Y + (k ? -22 : 34), p.l, { 'text-anchor': 'middle', 'font-size': 20, 'font-weight': 800, fill: k ? C.dark : C.g65 });
      T(gp, x - (k ? 12 : -12), Y + (k ? -46 : 56), p.t, { 'text-anchor': k ? 'end' : 'start', 'font-size': 16, fill: C.sub }) });
    var a0 = sx(F.pts[0].v) + 14, a1 = sx(F.pts[1].v) - 14, ga = h.at(svg, 2400, { 'data-fx': 'fade' });
    E('path', { d: 'M' + a0 + ' ' + Y + ' H' + a1, stroke: C.dark, 'stroke-width': 3 }, ga);
    /* 교차 조항 사슬 */
    var gc2 = h.at(svg, 2900, { 'data-fx': 'rise' }), cx = X0, cy = 400;
    T(gc2, cx, cy, s.chainLabel || '넘으면', { 'font-size': 16, 'font-weight': 700, fill: C.warn });
    var x = cx + 60;
    s.chain.forEach(function (t, k) { var w = h.textW(t, 16, true) + 28;
      E('rect', { x: x, y: cy - 22, width: w, height: 32, rx: 6, fill: k === s.chain.length - 1 ? C.warn : '#FFFFFF', stroke: C.warn, 'stroke-width': 1.5 }, gc2);
      T(gc2, x + w / 2, cy, t, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: k === s.chain.length - 1 ? '#FFFFFF' : C.warn });
      x += w; if (k < s.chain.length - 1) { E('path', { d: 'M' + (x + 4) + ' ' + (cy - 6) + ' H' + (x + 26), stroke: C.warn, 'stroke-width': 3 }, gc2); h.tri(gc2, x + 30, cy - 6, false, 7, C.warn, { transform: 'rotate(-90 ' + (x + 30) + ' ' + (cy - 6) + ')' }); x += 38 } });
    var gx = h.at(svg, 3300, { 'data-fx': 'fade' });
    T(gx, X0, 456, s.fixLabel || '풀 길', { 'font-size': 16, 'font-weight': 700, fill: C.main });
    T(gx, X0 + 60, 456, s.fix, { 'font-size': 18, 'font-weight': 700, fill: C.ink });
  };
})();
