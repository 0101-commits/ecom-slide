/* nestsq(정식 부품) — 겹친 정사각 포함 관계. 왼쪽 아래 모서리를 맞춘 정사각 3~5겹, 넓이 = 값(한 변 = √값). 밖에서 안으로 갈수록 짙은 초록, 맨 안 = 초점.
   이름과 값은 각 정사각이 드러난 ㄱ 자 띠의 오른쪽 위에 직접(범례 없음). 본문 1168×512 좌표.
   levels[{name, val, v}]  겹 3~5(밖에서 안으로, v = 넓이 값, val = 보이는 값 글)
   neckAt, neck, neck2     병목 겹 번호(0부터, 없으면 맨 안)에 굵은 테두리 + 오른쪽 이름표 두 줄
   trackTitle, track[{name, c, v}]  옆 막대(v = 0~1 몫, c = 보이는 값 글). track 이 없으면 옆 막대를 끔
   impl[2줄]  시사점 */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  ECOM.parts.nestsq = function (bd, s, ctx) {
    var svg = ctx.svg(512), L = s.levels || [], X0 = 24, Y0 = 500, S0 = 488, vmax = L.length ? L[0].v : 1;
    var F0 = [C.g08, C.g18, C.g40, C.g65, C.main], K0 = [C.dark, C.dark, C.dark, '#FFFFFF', '#FFFFFF'], o5 = 5 - Math.min(5, L.length);
    L = L.slice(0, 5); var fills = F0.slice(o5), ink = K0.slice(o5), wink = function (i) { return ink[i] === '#FFFFFF' ? '#FFFFFF' : C.sub };
    L.forEach(function (lv, i) {
      var side = S0 * Math.sqrt(lv.v / vmax), x = X0, y = Y0 - side, g = h.at(svg, i * 380, { 'data-fx': i ? 'pop' : 'fade', 'data-ms': 420, 'data-key': lv.name });
      E('rect', { x: x, y: y, width: side, height: side, fill: fills[i], 'data-keep': 1 }, g);
      var last = i === L.length - 1, tx = last ? x + 14 : x + side - 14, an = last ? 'start' : 'end';
      T(g, tx, y + 30, lv.name, { 'text-anchor': an, 'font-size': last ? 20 : 18, 'font-weight': 700, fill: ink[i] });
      T(g, tx, y + 54, lv.val, { 'text-anchor': an, 'font-size': 16, fill: wink(i) });
    });
    /* 맨 안 고리 강조: 테두리 + 병목 이름표(헤드 뒷절을 그림으로) */
    var nk = s.neckAt != null ? Math.max(0, Math.min(L.length - 1, s.neckAt)) : L.length - 1, nc = nk ? ink[nk - 1] : C.ink;
    if (L.length) {
      var lv = L[nk], sd = S0 * Math.sqrt(lv.v / vmax), gb = h.at(svg, L.length * 380 + 100, { 'data-fx': 'pop', 'data-ms': 360 });
      E('rect', { x: X0 + 1.5, y: Y0 - sd + 1.5, width: sd - 3, height: sd - 3, fill: 'none', stroke: C.dark, 'stroke-width': 3, 'data-keep': 1 }, gb);
      /* 이름표가 바깥 겹 테두리에 걸치면 그 테두리 밖으로 옮김 */
      var lw = Math.max(h.textW(s.neck || '', 16, true), s.neck2 ? h.textW(s.neck2, 16) : 0), lx = X0 + sd + 24;
      for (var j = nk - 1; j >= 0; j--) { var ej = X0 + S0 * Math.sqrt(L[j].v / vmax); if (lx < ej && lx + lw > ej - 8) lx = ej + 24 }
      nc = C.ink;   /* 이름표가 놓인 겹의 글 색(모든 겹 밖이면 먹색) */
      for (var r = 0; r < L.length; r++) if (X0 + S0 * Math.sqrt(L[r].v / vmax) > lx + lw) nc = ink[r];
      E('path', { d: 'M' + (X0 + sd + 6) + ' ' + (Y0 - sd / 2) + ' H' + (lx - 6), fill: 'none', stroke: nc, 'stroke-width': 1.5 }, gb);
      T(gb, lx, Y0 - sd / 2 - 4, s.neck || '', { 'font-size': 16, 'font-weight': 700, fill: nc });
      if (s.neck2) T(gb, lx, Y0 - sd / 2 + 18, s.neck2, { 'font-size': 16, fill: nc });
    }
    /* 오른쪽: 1달러 따라가기 */
    var X1 = 560, gr = h.at(svg, L.length * 380 + 200, { 'data-fx': 'fade', 'data-ms': 360 });
    if ((s.track || []).length) T(gr, X1, 40, s.trackTitle || '', { 'font-size': 18, 'font-weight': 700, fill: C.ink });
    (s.track || []).forEach(function (t, i) {
      var y = 84 + i * 44, w = 360 * t.v, last = i === s.track.length - 1;
      E('rect', { x: X1, y: y, width: 360, height: 22, fill: C.well }, gr);
      E('rect', { x: X1, y: y, width: w, height: 22, fill: last ? C.main : C.g40, 'data-at': L.length * 380 + 300 + i * 160, 'data-fx': 'growx', 'data-ms': 420 }, svg);
      T(gr, X1 + 372, y + 17, t.name, { 'font-size': 16, fill: C.sub });
      T(gr, X1 + 600, y + 17, t.c, { 'text-anchor': 'end', 'font-size': 18, 'font-weight': 700, fill: last ? C.main : C.ink });
    });
    if (!(s.impl || []).length) return;
    var gi = h.at(svg, L.length * 380 + 1200, { 'data-fx': 'rise', 'data-ms': 360 }), yi = (s.track || []).length ? 84 + s.track.length * 44 + 40 : 40;
    E('rect', { x: X1, y: yi, width: 64, height: 28, rx: 6, fill: C.g18 }, gi);
    T(gi, X1 + 32, yi + 20, '시사점', { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.dark });
    (s.impl || []).forEach(function (t, i) { T(gi, X1, yi + 64 + i * 28, t, { 'font-size': 18, 'font-weight': 700, fill: C.ink }) });
  };
})();
