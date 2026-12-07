/* plansite(정식 부품) — 위에서 본 단지 배치. 왼쪽 하천, 점선 부지 경계, 가운데 가로 길. 건물 = 옅은 회색 지붕 판 + 오른쪽 아래 그림자,
   전력과 물 설비만 초록. 선 두 종류: 전력 = 짙은 초록 실선, 물 = 속이 빈 관(초록 8 + 흰 3). 값은 선 옆에 직접. 본문 1168×512 좌표.
   부지 격자 = 5열 × 2줄 = 칸 1~10(위 줄 1~5, 아래 줄 6~10). 1열, 5열은 좁은 칸(설비), 2~4열은 넓은 칸(건물)
   items[{cell, type, t}]  type: bldg(건물, 8까지) | water(용수 처리) | waste(폐수 처리) | power(변전소) | gas(가스 저장, 회색 점선 판)
                           전력선 = 밖 송전선 → power → 길 → 위 줄 건물, 물관 = 하천 → water → 길 → 아래 줄 건물, waste → 하천(경로는 칸에서 저절로)
   note{t, s}              건물 요약(오른쪽 가운데)
   values[{at:'intake|outflow|power', t, v, s}]  값 이름표 3까지(취수, 방류, 송전)
   split{t, items[{t, v, s}]}  부지 나눔 세로 막대(값 비례, 마지막 칸 초록) */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  var COLS = [[164, 136], [314, 178], [511, 178], [708, 178], [902, 106]], ROWS = [40, 268], CH = 192;
  var AT = { intake: [10, 44], outflow: [10, 446], power: [1030, 140] };
  function pipe(p, d, t) {
    E('path', { d: d, fill: 'none', stroke: C.g65, 'stroke-width': 8, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', 'data-at': t, 'data-fx': 'draw', 'data-ms': 600 }, p);
    E('path', { d: d, fill: 'none', stroke: '#FFFFFF', 'stroke-width': 3, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', 'data-at': t + 80, 'data-fx': 'draw', 'data-ms': 600 }, p);
  }
  function head(p, x, y, dir, col, t) {
    var s = 9, d = dir === 'r' ? 'M' + (x - s) + ' ' + (y - s) + ' L' + x + ' ' + y + ' L' + (x - s) + ' ' + (y + s) : 'M' + (x + s) + ' ' + (y - s) + ' L' + x + ' ' + y + ' L' + (x + s) + ' ' + (y + s);
    E('path', { d: d, fill: 'none', stroke: col, 'stroke-width': 3, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'data-at': t, 'data-fx': 'fade', 'data-ms': 200 }, p);
  }
  function cellOf(n) { var i = Math.max(0, Math.min(9, (n || 1) - 1)), c = COLS[i % 5]; return { x: c[0], w: c[1], y: ROWS[Math.floor(i / 5)], row: Math.floor(i / 5) } }

  ECOM.parts.plansite = function (bd, s, ctx) {
    var svg = ctx.svg(512), items = (s.items || []).map(function (it) { return Object.assign(cellOf(it.cell), it) });
    var by = function (t) { return items.filter(function (it) { return it.type === t })[0] };
    /* 하천과 부지 경계, 길 */
    var g0 = h.at(svg, 0, { 'data-fx': 'fade', 'data-ms': 400 });
    E('path', { d: 'M0 0 H98 C126 90 84 170 112 256 C136 330 96 420 108 512 H0 Z', fill: C.g08 }, g0);
    [[30, 150], [64, 210], [36, 300], [70, 360]].forEach(function (w) { E('path', { d: 'M' + w[0] + ' ' + w[1] + ' q8 -6 16 0 t16 0', fill: 'none', stroke: C.g18, 'stroke-width': 1.5 }, g0) });
    E('rect', { x: 148, y: 22, width: 870, height: 470, rx: 6, fill: 'none', stroke: C.axis, 'stroke-width': 1.5, 'stroke-dasharray': '6 5' }, g0);
    E('rect', { x: 150, y: 238, width: 866, height: 24, fill: C.well }, g0);
    /* 설비(초록 = 전력과 물, 회색 = 가스) */
    var gu = h.at(svg, 200, { 'data-fx': 'rise', 'data-ms': 420 });
    function pad(it, on) { E('rect', { x: it.x, y: it.y, width: it.w, height: CH, fill: on ? C.g08 : 'none', stroke: on ? C.g65 : C.axis, 'stroke-width': 1.5, 'stroke-dasharray': '5 4', 'data-keep': 1 }, gu) }
    function tank(x, y, r) { E('circle', { cx: x, cy: y, r: 24, fill: C.g18 }, gu); E('circle', { cx: x, cy: y, r: r, fill: C.g40 }, gu) }
    items.forEach(function (it) {
      var x = it.x, y = it.y, w = it.w;
      if (it.type === 'water') { pad(it, 1); [[x + 34, y + 44], [x + w - 36, y + 44], [x + 34, y + 108], [x + w - 36, y + 108]].forEach(function (c) { tank(c[0], c[1], 8) }); E('rect', { x: x + 10, y: y + 146, width: w - 20, height: 12, fill: C.g40 }, gu) }
      else if (it.type === 'waste') { pad(it, 1); tank(x + 34, y + 44, 9); tank(x + w - 36, y + 44, 9); [86, 108, 130].forEach(function (dy) { E('rect', { x: x + 10, y: y + dy, width: w - 20, height: 14, fill: C.g40 }, gu) }) }
      else if (it.type === 'power') { pad(it, 1);
        for (var r = 0; r < 4; r++) for (var c = 0; c < 3; c++) E('rect', { x: x + 12 + c * 30, y: y + 22 + r * 32, width: 20, height: 16, rx: 2, fill: C.g65 }, gu);
        [16, 48, 80, 112].forEach(function (dy) { E('line', { x1: x + 10, x2: x + w - 10, y1: y + dy, y2: y + dy, stroke: C.dark, 'stroke-width': 1.5 }, gu) }) }
      else if (it.type === 'gas') { pad(it, 0); for (var q = 0; q < 6; q++) E('circle', { cx: x + 30 + (q % 2) * 46, cy: y + 38 + Math.floor(q / 2) * 44, r: 16, fill: C.gray }, gu) }
      else return;
      T(gu, x + (w < 120 ? 12 : 10), y + (it.row ? 180 : 182), it.t || '', { 'font-size': 16, 'font-weight': 700, fill: it.type === 'gas' ? C.mute : C.dark });
    });
    /* 건물: 지붕 판 + 안쪽 지붕 + 가장자리 지붕 설비, 길 쪽 지원동(T 자) */
    var bl = items.filter(function (it) { return it.type === 'bldg' }).slice(0, 8).sort(function (a, b) { return a.row - b.row || a.x - b.x });
    bl.forEach(function (it, k) {
      var x = it.x, y = it.y, w = it.w, j = it.row, g = h.at(svg, 420 + k * 90, { 'data-fx': 'rise', 'data-ms': 380 });
      var my = j ? y + 36 : y, sy = j ? y : y + 156, nu = Math.floor((w - 36) / 21) + 1;
      E('rect', { x: x + 6, y: my + 6, width: w, height: 156, fill: C.line }, g);
      E('rect', { x: x + 20, y: sy, width: w - 40, height: 36, fill: C.gray }, g);
      E('rect', { x: x, y: my, width: w, height: 156, fill: C.light, 'data-keep': 1 }, g);
      E('rect', { x: x + 16, y: my + 32, width: w - 32, height: 92, fill: '#D6DDD9' }, g);
      var uy = j ? my + 134 : my + 10;
      for (var u = 0; u < nu; u++) E('rect', { x: x + 18 + u * 21, y: uy, width: 12, height: 12, fill: C.axis }, g);
      T(g, x + w / 2, my + 84, it.t || '', { 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 700, fill: C.mute });
    });
    if (s.note) {
      var gf = h.at(svg, 1000, { 'data-fx': 'fade', 'data-ms': 300 });
      T(gf, 1030, 236, s.note.t || '', { 'font-size': 18, 'font-weight': 700, fill: C.sub });
      if (s.note.s) T(gf, 1030, 258, s.note.s, { 'font-size': 16, fill: C.mute });
    }
    var cx = {}; bl.forEach(function (it) { cx[it.x] = it.w });
    var xs = Object.keys(cx).map(Number).sort(function (a, b) { return a - b });
    /* 전력: 밖 송전선 → 변전소 → 길 따라 건물마다 */
    var P = by('power');
    if (P && xs.length) {
      var gp = h.at(svg, 1200, { 'data-fx': 'fade', 'data-ms': 300 }), px = P.x + P.w;
      [56, 66].forEach(function (dy) { E('line', { x1: px, x2: 1168, y1: P.y + dy, y2: P.y + dy, stroke: C.dark, 'stroke-width': 1.5 }, gp) });
      [38, 92, 146].forEach(function (dx) { var x = px + dx, y0 = P.y + 49, y1 = P.y + 73;
        E('path', { d: 'M' + (x - 7) + ' ' + y0 + ' L' + (x + 7) + ' ' + y1 + ' M' + (x + 7) + ' ' + y0 + ' L' + (x - 7) + ' ' + y1, stroke: C.dark, 'stroke-width': 1.5 }, gp);
        E('rect', { x: x - 7, y: y0, width: 14, height: 24, fill: 'none', stroke: C.dark, 'stroke-width': 1.5 }, gp) });
      E('path', { d: 'M' + P.x + ' ' + (P.y + 146) + ' H' + (P.x - 6) + ' V244 H' + (xs[0] + cx[xs[0]] / 2), fill: 'none', stroke: C.dark, 'stroke-width': 5, 'stroke-linejoin': 'round', 'data-at': 1500, 'data-fx': 'draw', 'data-ms': 700 }, svg);
      xs.forEach(function (x, i) { E('path', { d: 'M' + (x + cx[x] / 2) + ' 232 V256', stroke: C.dark, 'stroke-width': 5, 'data-at': 2100 + i * 80, 'data-fx': 'fade', 'data-ms': 220 }, svg) });
    }
    /* 물: 하천 취수 → 용수 처리 → 길 따라 건물마다, 폐수 처리 → 하천 방류 */
    var W = by('water'), X = by('waste');
    if (W) {
      pipe(svg, 'M96 ' + (W.y + 70) + ' H' + W.x, 2400); head(svg, W.x - 4, W.y + 70, 'r', C.g65, 2900);
      if (xs.length) {
        var last = xs[xs.length - 1];
        pipe(svg, 'M' + (W.x + W.w) + ' ' + (W.y + 160) + ' H' + (W.x + W.w + 8) + ' V255 H' + (last + cx[last] - 59), 2700);
        xs.forEach(function (x, i) { E('path', { d: 'M' + (x + cx[x] - 59) + ' 248 V262', stroke: C.g65, 'stroke-width': 8, 'data-at': 3200 + i * 80, 'data-fx': 'fade', 'data-ms': 220 }, svg) });
      }
    }
    if (X) { pipe(svg, 'M' + X.x + ' ' + (X.y + 136) + ' H104', 3400); head(svg, 106, X.y + 136, 'l', C.g65, 3900) }
    /* 값 이름표(3까지) */
    var gv = h.at(svg, 4000, { 'data-fx': 'fade', 'data-ms': 320 });
    (s.values || []).slice(0, 3).forEach(function (v) {
      var p = AT[v.at] || AT.intake, big = v.at === 'power', vy = p[1] + (big ? 32 : 26);
      T(gv, p[0], p[1], v.t || '', { 'font-size': 16, fill: C.sub });
      if (v.v) T(gv, p[0], vy, v.v, { 'font-size': big ? 26 : 20, 'font-weight': 700, fill: big ? C.dark : C.main });
      if (v.s) T(gv, p[0], vy + 24, v.s, { 'font-size': 16, fill: C.mute });
    });
    /* 부지 나눔 막대 */
    var sp = s.split, si = (sp && sp.items) || [];
    if (si.length) {
      var gb = h.at(svg, 4400, { 'data-fx': 'rise', 'data-ms': 420 }), tot = si.reduce(function (a, b) { return a + (b.v || 0) }, 0) || 1, y = 316, BH = 150;
      T(gb, 1030, 300, sp.t || '', { 'font-size': 16, 'font-weight': 700, fill: C.ink });
      si.forEach(function (it, i) {
        var lastI = i === si.length - 1, hh = lastI ? 316 + BH - y : Math.round(BH * (it.v || 0) / tot);
        E('rect', { x: 1030, y: y, width: 28, height: hh, fill: lastI ? C.main : C.gray }, gb);
        var ty = lastI ? y + hh / 2 - 2 : y + hh / 2 + 7;
        T(gb, 1066, ty, it.t || '', { 'font-size': 18, 'font-weight': 700, fill: lastI ? C.main : C.sub });
        if (it.s) T(gb, 1066, ty + 22, it.s, { 'font-size': 16, fill: C.mute });
        y += hh;
      });
    }
  };
})();
