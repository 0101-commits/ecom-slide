/* xsect(정식 부품) — 잘라 본 단면 + 확대 원. 비스듬한 깊이를 준 단면 블록(면 3단 명암, 윤곽선 없음)에 한 곳을 작은 원으로 짚고
   바깥 접선 두 줄로 큰 원에 이어 그 안에 확대 단면(왼쪽 칩 바닥, 오른쪽 쌓은 칩 바닥, 아래 판과 배선)을 그림. 본문 1168×512 좌표.
   layers[{t, h}]       아래에서 위로 바닥 판(1~6). 맨 아래 = 기판(아래 땜 공), 그 위 = 실리콘 판(아래 범프, 세로 비아). 한 층 올라갈 때마다 양쪽 36 안으로
   chips[{t, sub, x, w, n}]  맨 위 판에 얹는 칩. n(단 수)이 있으면 n 단 쌓은 칩 + 베이스 다이, 없으면 통 칩(가운데 t 크게, sub 작게). x 없으면 가운데 맞춰 8 간격
   group{t, s, tag}     쌓은 칩 묶음 이름(왼쪽 위 t 굵게, s 작게), 이어진 쌓은 칩마다 위 꺾쇠, 둘째 묶음 위 tag
   zoom{x, left, right, layer, wires, labels[{at:'bump|wire|layer', t, s[], v}]}  확대할 자리 x(없으면 통 칩과 오른쪽 쌓은 칩 사이),
                        원 안 이름 left(왼쪽 칩), right(오른쪽 칩 바닥), layer(판, 없으면 맨 위 판 이름), 배선 줄 수 wires(1~6), 원 밖 이름표 labels(3까지)
   impl                 아래 시사점 한 줄(글 또는 [글]) */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  var DX = 20, DY = -13, TOP = 122, BOT = 470, C2 = [864, 226], R2 = 196;
  var AT = { bump: [1036, 180], wire: [1014, 270], layer: [1000, 330] };
  function blk(p, x, y, w, hh, cf, ct, cs, a) {
    var g = E('g', a || {}, p);
    E('path', { d: 'M' + x + ' ' + y + ' L' + (x + DX) + ' ' + (y + DY) + ' L' + (x + w + DX) + ' ' + (y + DY) + ' L' + (x + w) + ' ' + y + ' Z', fill: ct }, g);
    E('path', { d: 'M' + (x + w) + ' ' + y + ' L' + (x + w + DX) + ' ' + (y + DY) + ' L' + (x + w + DX) + ' ' + (y + hh + DY) + ' L' + (x + w) + ' ' + (y + hh) + ' Z', fill: cs }, g);
    E('rect', { x: x, y: y, width: w, height: hh, fill: cf }, g);
    return g;
  }
  /* 쌓은 칩 한 더미: 위 n 단 + 아래 베이스 다이, 옆면도 단마다 줄 */
  function stack(p, x, y0, w, y1, n, t) {
    var g = h.at(p, t, { 'data-fx': 'rise', 'data-ms': 420 }), base = 24, lh = (y1 - base - y0) / n;
    E('path', { d: 'M' + x + ' ' + y0 + ' L' + (x + DX) + ' ' + (y0 + DY) + ' L' + (x + w + DX) + ' ' + (y0 + DY) + ' L' + (x + w) + ' ' + y0 + ' Z', fill: C.g65 }, g);
    E('rect', { x: x, y: y0, width: w, height: y1 - y0, fill: C.g18 }, g);
    for (var i = 0; i < n; i++) {
      var yy = y0 + i * lh, hh = lh - 2.5;
      E('rect', { x: x, y: yy, width: w, height: hh, fill: C.main }, g);
      E('path', { d: 'M' + (x + w) + ' ' + yy + ' L' + (x + w + DX) + ' ' + (yy + DY) + ' L' + (x + w + DX) + ' ' + (yy + hh + DY) + ' L' + (x + w) + ' ' + (yy + hh) + ' Z', fill: C.dark }, g);
    }
    var yb = y1 - base;
    E('rect', { x: x, y: yb, width: w, height: base, fill: '#0B3D2E' }, g);
    E('path', { d: 'M' + (x + w) + ' ' + yb + ' L' + (x + w + DX) + ' ' + (yb + DY) + ' L' + (x + w + DX) + ' ' + (y1 + DY) + ' L' + (x + w) + ' ' + y1 + ' Z', fill: '#062A1F' }, g);
    return g;
  }
  function tangents(c1, r1, c2, r2) {
    var dx = c2[0] - c1[0], dy = c2[1] - c1[1], d = Math.hypot(dx, dy), b = Math.atan2(dy, dx), a = Math.acos((r1 - r2) / d);
    return [b + a, b - a].map(function (t) { return [[c1[0] + r1 * Math.cos(t), c1[1] + r1 * Math.sin(t)], [c2[0] + r2 * Math.cos(t), c2[1] + r2 * Math.sin(t)]] });
  }

  ECOM.parts.xsect = function (bd, s, ctx) {
    var svg = ctx.svg(512), L = (s.layers || []).slice(0, 6), z = s.zoom || {};
    /* ── 바닥 판(아래에서 위로) ── */
    var y = BOT, top = null;
    L.forEach(function (l, i) {
      var hh = l.h || 40, x = 30 + 36 * i, w = 620 - 72 * i;
      y = i ? y - 12 - hh : BOT - hh;
      if (i === 0) {
        var g0 = h.at(svg, 0, { 'data-fx': 'fade', 'data-ms': 360 });
        for (var bx = x + 22; bx <= x + w - 16; bx += 26) E('circle', { cx: bx, cy: y + hh + 11, r: 9, fill: C.axis }, g0);
        blk(g0, x, y, w, hh, C.line, C.well, C.gray);
        [y + 10, y + hh - 8].forEach(function (yy) { E('line', { x1: x + 120, x2: x + w - 10, y1: yy, y2: yy, stroke: C.gray, 'stroke-width': 1.5, 'stroke-dasharray': '22 8' }, g0) });
        T(g0, x + 14, y + 29, l.t || '', { 'font-size': 16, fill: C.mute });
      } else {
        var odd = i % 2 === 1, g1 = h.at(svg, 220 * i, { 'data-fx': 'rise', 'data-ms': 380 });
        for (var cx = x + 14; cx <= x + w - 14; cx += 24) E('circle', { cx: cx, cy: y + hh + 6, r: 6, fill: C.axis }, g1);
        blk(g1, x, y, w, hh, odd ? C.g40 : C.line, odd ? C.g18 : C.well, odd ? C.g65 : C.gray);
        E('line', { x1: x + 154, x2: x + w - 4, y1: y + 7, y2: y + 7, stroke: C.g65, 'stroke-width': 1.5 }, g1);
        for (var vx = x + 170; vx < x + w - 14; vx += 36) E('rect', { x: vx, y: y + 7, width: 3, height: hh - 7, fill: C.g65 }, g1);
        T(g1, x + 14, y + 25, l.t || '', { 'font-size': 16, fill: C.dark, 'font-weight': 700 });
      }
      top = { x: x, w: w, y: y, t: l.t };
    });
    if (!top) return;
    /* ── 칩(맨 위 판 위) ── */
    var yc = top.y - 6, chips = (s.chips || []).map(function (c) { return Object.assign({}, c) });
    var tw = chips.reduce(function (a, c) { return a + (c.w || 72) }, 0) + 8 * Math.max(0, chips.length - 1), cx0 = top.x + (top.w - tw) / 2;
    chips.forEach(function (c) { c.w = c.w || 72; if (c.x == null) c.x = cx0; cx0 = c.x + c.w + 8 });
    var gb = h.at(svg, 420, { 'data-fx': 'fade', 'data-ms': 300 });
    chips.forEach(function (d) { for (var mx = d.x + 6; mx < d.x + d.w - 4; mx += 11) E('rect', { x: mx, y: yc, width: 5, height: 6, fill: C.axis }, gb) });
    var gg = h.at(svg, 560, { 'data-fx': 'rise', 'data-ms': 420 }), mid = TOP + (yc - TOP) / 2, k = 0;
    chips.forEach(function (c) {
      if (c.n) { stack(svg, c.x, TOP, c.w, yc, c.n, 760 + k * 140); k++; return }
      blk(gg, c.x, TOP, c.w, yc - TOP, C.gray, C.light, C.axis);
      T(gg, c.x + c.w / 2, mid - 7, c.t || '', { 'text-anchor': 'middle', 'font-size': 26, 'font-weight': 700, fill: C.sub });
      if (c.sub) T(gg, c.x + c.w / 2, mid + 19, c.sub, { 'text-anchor': 'middle', 'font-size': 16, fill: C.sub });
    });
    /* 쌓은 칩 묶음 이름표: 이어진 쌓은 칩마다 꺾쇠 */
    var runs = [], cur = null;
    chips.forEach(function (c) { if (c.n) { if (!cur) { cur = [c.x, 0]; runs.push(cur) } cur[1] = c.x + c.w + DX } else cur = null });
    if (s.group && runs.length) {
      var gl = h.at(svg, 1400, { 'data-fx': 'fade', 'data-ms': 320 });
      runs.forEach(function (r) { E('path', { d: 'M' + r[0] + ' 104 V94 H' + r[1] + ' V104', fill: 'none', stroke: C.dark, 'stroke-width': 1.5 }, gl) });
      T(gl, runs[0][0], 54, s.group.t || '', { 'font-size': 20, 'font-weight': 700, fill: C.dark });
      if (s.group.s) T(gl, runs[0][0], 80, s.group.s, { 'font-size': 16, fill: C.sub });
      if (s.group.tag && runs[1]) T(gl, (runs[1][0] + runs[1][1]) / 2, 80, s.group.tag, { 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 700, fill: C.dark });
    }
    /* ── 확대 원 ── */
    var zx = z.x;
    if (zx == null) chips.forEach(function (c, i) { var nx = chips[i + 1]; if (zx == null && !c.n && nx && nx.n) zx = (c.x + c.w + nx.x) / 2 });
    if (zx == null) return;
    var c1 = [zx, top.y + 8], r1 = 40, c2 = C2, r2 = R2, tg = tangents(c1, r1, c2, r2);
    var gz = h.at(svg, 1800, { 'data-fx': 'fade', 'data-ms': 360 });
    tg.forEach(function (Ln) { E('line', { x1: Ln[0][0], y1: Ln[0][1], x2: Ln[1][0], y2: Ln[1][1], stroke: C.axis, 'stroke-width': 1.5 }, gz) });
    E('circle', { cx: c1[0], cy: c1[1], r: r1, fill: 'none', stroke: C.dark, 'stroke-width': 1.5 }, gz);
    var cid = 'xz' + Math.random().toString(36).slice(2, 7), defs = E('defs', {}, svg), cp = E('clipPath', { id: cid }, defs);
    E('circle', { cx: c2[0], cy: c2[1], r: r2 }, cp);
    var gc = h.at(svg, 2000, { 'data-fx': 'pop', 'data-ms': 420 });
    E('circle', { cx: c2[0], cy: c2[1], r: r2, fill: '#FFFFFF' }, gc);
    var zi = E('g', { 'clip-path': 'url(#' + cid + ')' }, gc);
    /* 원 안: 왼쪽 칩 바닥, 오른쪽 쌓은 칩 바닥(맨 아래 단 + 범프 + 베이스 다이), 아래 판, 기판 */
    E('rect', { x: 640, y: 20, width: 198, height: 150, fill: C.gray }, zi);
    E('rect', { x: 890, y: 20, width: 210, height: 64, fill: C.main }, zi);
    E('rect', { x: 890, y: 84, width: 210, height: 14, fill: C.g18 }, zi);
    for (var ux = 902; ux < 1090; ux += 22) E('rect', { x: ux, y: 84, width: 10, height: 14, fill: C.axis }, zi);
    E('rect', { x: 890, y: 98, width: 210, height: 72, fill: '#0B3D2E' }, zi);
    E('rect', { x: 640, y: 190, width: 460, height: 156, fill: C.g18 }, zi);
    E('line', { x1: 640, x2: 1100, y1: 191.5, y2: 191.5, stroke: C.g40, 'stroke-width': 3 }, zi);
    E('rect', { x: 640, y: 374, width: 460, height: 70, fill: C.line }, zi);
    E('line', { x1: 640, x2: 1100, y1: 398, y2: 398, stroke: C.gray, 'stroke-width': 3, 'stroke-dasharray': '30 10' }, zi);
    var nw = Math.max(1, Math.min(6, z.wires || 6)), gp = [], hp = [];
    for (var q = 0; q < nw; q++) { gp.push(828 - q * 22); hp.push(904 + q * 22) }
    gp.concat(hp, [696, 1036]).forEach(function (x) { E('rect', { x: x - 6, y: 170, width: 12, height: 20, rx: 2, fill: C.axis }, zi) });
    [696, 1036].forEach(function (x) { E('rect', { x: x - 2.5, y: 190, width: 5, height: 156, fill: C.g40 }, zi) });
    for (var b = 0; b < 5; b++) E('circle', { cx: 754 + b * 60, cy: 360, r: 13, fill: C.axis }, zi);
    if (z.left) T(zi, 712, 140, z.left, { 'font-size': 20, 'font-weight': 700, fill: C.sub });
    if (z.right) T(zi, 904, 140, z.right, { 'font-size': 16, 'font-weight': 700, fill: '#FFFFFF' });
    T(zi, 722, 336, z.layer || top.t || '', { 'font-size': 16, 'font-weight': 700, fill: C.dark });
    /* 배선: 안쪽 짝일수록 얕게 */
    gp.forEach(function (gx, i) {
      var yy = 210 + i * 21;
      E('path', { d: h.orthoD([gx, 190], [hp[i], 190], [[gx, yy], [hp[i], yy]], 8), fill: 'none', stroke: C.main, 'stroke-width': 3, 'stroke-linejoin': 'round', 'data-at': 2500 + i * 120, 'data-fx': 'draw', 'data-ms': 520 }, svg).setAttribute('clip-path', 'url(#' + cid + ')');
    });
    E('circle', { cx: c2[0], cy: c2[1], r: r2, fill: 'none', stroke: C.gray, 'stroke-width': 3, 'data-at': 2000, 'data-fx': 'pop', 'data-ms': 420 }, svg);
    /* 원 밖 오른쪽 이름표(3까지) */
    var gr = h.at(svg, 3300, { 'data-fx': 'fade', 'data-ms': 320 });
    (z.labels || []).slice(0, 3).forEach(function (lb) {
      var p = AT[lb.at] || AT.bump, ty = p[1] - (lb.v ? 18 : 6), sub = [].concat(lb.s || []);
      E('line', { x1: p[0] + 6, x2: 1062, y1: p[1], y2: p[1], stroke: C.dark, 'stroke-width': 1.5 }, gr);
      E('circle', { cx: p[0], cy: p[1], r: 3.5, fill: C.dark }, gr);
      T(gr, 1070, ty, lb.t || '', { 'font-size': 18, 'font-weight': 700, fill: C.dark });
      sub.forEach(function (t, i) { T(gr, 1070, ty + 22 + i * 20, t, { 'font-size': 16, fill: C.sub }) });
      if (lb.v) T(gr, 1070, ty + 22 + (sub.length - 1) * 20 + 24, lb.v, { 'font-size': 20, 'font-weight': 700, fill: C.main });
    });
    /* 아래 시사점 */
    var im = [].concat(s.impl || []);
    if (im.length) {
      var gi = h.at(svg, 3700, { 'data-fx': 'rise', 'data-ms': 360 });
      E('rect', { x: 700, y: 462, width: 64, height: 28, rx: 6, fill: C.g18 }, gi);
      T(gi, 732, 482, '시사점', { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.dark });
      im.slice(0, 1).forEach(function (t) { T(gi, 776, 482, t, { 'font-size': 18, 'font-weight': 700, fill: C.ink }) });
    }
  };
})();
