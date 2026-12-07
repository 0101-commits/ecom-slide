/* plantline(정식 부품) — 옆에서 본 설비 계통. 땅 띠 위에 설비를 옆모습 실루엣으로(왼쪽 밝게, 오른쪽 30% 어둡게, 윤곽선 없음),
   흐름은 초록 관, 막힌 곳만 갈색 점선 + X. 이름은 땅 띠 아래 한 줄에 같은 높이로. 본문 1168×512 좌표.
   units[{type, x, t, s, nx, label, share{t, v}}]  설비 차례(왼쪽에서 오른쪽, 7까지). x = 설비 왼쪽 끝, 이웃한 설비는 높이 396 관으로 저절로 이음
       type: ship(배와 바다, x 0 권장, 폭 214) | refinery(원료 탱크 + 탑 + 작은 탱크 둘, 폭 288) | furnace(가열로 + 굴뚝 셋, 폭 132)
             | spheres(구형 탱크 둘, 폭 137) | reactor(반응기 둘 + 건물, 폭 128) | containers(컨테이너 3단, 폭 112)
       t, s = 땅 띠 아래 구간 이름과 풀이(nx = 이름 가운데 x, 없으면 설비 가운데), label = 설비 위 작은 이름, share = 흐름 비중(이름 + 큰 값)
   blocked{from, to, tag, t, s}  막힌 구간 하나: from 설비 번호(0부터) → to 설비의 받는 곳까지 갈색 점선 + X, 왼쪽 위 이름표(tag 칩, t 굵게, s)
   impl[2줄]  오른쪽 위 시사점
   지도 간지(part layout 'map')는 ECOM.plantMap 으로 같은 units 를 줄여 그림(이번 장 구간만 초록 면, 나머지는 흰 면 + 회색 선) */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  /* 설비 종류: 폭, 들어오는 곳(in), 나가는 곳(out), 수입 받는 곳(imp), 작은 이름 자리(label), 비중 자리(share), 이름 가운데(nx) */
  var TY = {
    ship: { w: 214, in: 0, out: 202, nx: 107 }, refinery: { w: 288, in: 0, out: 288, imp: 231, label: [48, 392], share: [248, 214], nx: 144 },
    furnace: { w: 132, in: 0, out: 132, nx: 66 }, spheres: { w: 137, in: 2, out: 137, label: [69, 290], nx: 69 },
    reactor: { w: 128, in: 0, out: 128, nx: 64 }, containers: { w: 112, in: 0, out: 112, nx: 58 }
  };
  function vessel(g, x, y, w, hh, r) {
    E('path', { d: 'M' + x + ' ' + (y + hh) + ' V' + (y + r) + ' Q' + x + ' ' + y + ' ' + (x + r) + ' ' + y + ' H' + (x + w - r) + ' Q' + (x + w) + ' ' + y + ' ' + (x + w) + ' ' + (y + r) + ' V' + (y + hh) + ' Z', fill: C.light }, g);
    E('rect', { x: x + w * 0.66, y: y + r, width: w * 0.34, height: hh - r, fill: C.gray }, g);
  }
  function rails(g, x, w, ys) { ys.forEach(function (y) { E('line', { x1: x - 8, x2: x + w + 8, y1: y, y2: y, stroke: C.axis, 'stroke-width': 1.5 }, g) }) }
  function flow(p, d, t, w) { return E('path', { d: d, fill: 'none', stroke: C.main, 'stroke-width': w || 5, 'stroke-linejoin': 'round', 'data-at': t, 'data-fx': 'draw', 'data-ms': 480 }, p) }
  function tip(p, x, y, t, col) { E('path', { d: 'M' + (x - 10) + ' ' + (y - 8) + ' L' + x + ' ' + y + ' L' + (x - 10) + ' ' + (y + 8), fill: 'none', stroke: col || C.main, 'stroke-width': 3, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'data-at': t, 'data-fx': 'fade', 'data-ms': 200 }, p) }
  /* 설비 한 개(자세히) */
  var FULL = {
    ship: function (svg, x, t) {
      var g0 = h.at(svg, 0, { 'data-fx': 'fade', 'data-ms': 400 });
      E('rect', { x: x, y: 420, width: 214, height: 40, fill: C.g08 }, g0);
      [[30, 438], [96, 446], [160, 436]].forEach(function (w) { E('path', { d: 'M' + (x + w[0]) + ' ' + w[1] + ' q8 -5 16 0 t16 0', fill: 'none', stroke: C.g18, 'stroke-width': 1.5 }, g0) });
      var gs = h.at(svg, t, { 'data-fx': 'rise', 'data-ms': 420 });
      E('path', { d: 'M' + (x + 18) + ' 392 H' + (x + 202) + ' L' + (x + 188) + ' 424 H' + (x + 34) + ' Z', fill: C.axis }, gs);
      E('rect', { x: x + 30, y: 344, width: 30, height: 48, fill: C.gray }, gs);
      E('rect', { x: x + 30, y: 344, width: 30, height: 10, fill: C.axis }, gs);
      E('line', { x1: x + 36, x2: x + 54, y1: 364, y2: 364, stroke: '#FFFFFF', 'stroke-width': 3 }, gs);
      [72, 112, 152].forEach(function (d) { var xx = x + d; E('path', { d: 'M' + xx + ' 392 V382 Q' + xx + ' 374 ' + (xx + 8) + ' 374 H' + (xx + 22) + ' Q' + (xx + 30) + ' 374 ' + (xx + 30) + ' 382 V392 Z', fill: C.gray }, gs) });
      E('line', { x1: x + 66, x2: x + 190, y1: 386, y2: 386, stroke: C.light, 'stroke-width': 1.5 }, gs);
      return gs;
    },
    refinery: function (svg, x, t) {
      var gr = h.at(svg, t, { 'data-fx': 'rise', 'data-ms': 420 });
      vessel(gr, x, 322, 96, 108, 10); vessel(gr, x + 130, 64, 44, 366, 22);
      rails(gr, x + 130, 44, [110, 150, 190, 230, 270, 310, 350, 390]);
      vessel(gr, x + 214, 326, 34, 104, 12); vessel(gr, x + 254, 326, 34, 104, 12);
      E('path', { d: 'M' + (x + 96) + ' 404 H' + (x + 130), stroke: C.axis, 'stroke-width': 3, 'data-at': 1300, 'data-fx': 'draw', 'data-ms': 300 }, svg);
      flow(svg, 'M' + (x + 174) + ' 170 H' + (x + 236) + ' V320', 1500); tip(svg, x + 236, 322, 1950, C.main);
      return gr;
    },
    furnace: function (svg, x, t) {
      var gn = h.at(svg, t, { 'data-fx': 'rise', 'data-ms': 420 });
      [16, 48, 80].forEach(function (d) { E('rect', { x: x + d, y: 116, width: 16, height: 190, fill: C.gray }, gn); E('rect', { x: x + d - 3, y: 112, width: 22, height: 8, fill: C.axis }, gn) });
      E('rect', { x: x, y: 300, width: 132, height: 130, fill: C.light }, gn);
      E('rect', { x: x + 90, y: 300, width: 42, height: 130, fill: C.gray }, gn);
      E('rect', { x: x, y: 300, width: 132, height: 12, fill: C.axis }, gn);
      for (var b = 0; b < 4; b++) E('rect', { x: x + 12 + b * 28, y: 340, width: 16, height: 36, fill: C.gray }, gn);
      return gn;
    },
    spheres: function (svg, x, t) {
      var ge = h.at(svg, t, { 'data-fx': 'rise', 'data-ms': 420 });
      [x + 34, x + 104].forEach(function (cx) {
        [-24, -8, 8, 24].forEach(function (dx) { E('line', { x1: cx + dx, x2: cx + dx, y1: 360, y2: 430, stroke: C.axis, 'stroke-width': 3 }, ge) });
        E('circle', { cx: cx, cy: 336, r: 34, fill: C.light }, ge);
        E('path', { d: 'M' + (cx + 8) + ' ' + (336 - 33) + ' A34 34 0 0 1 ' + (cx + 8) + ' ' + (336 + 33) + ' Z', fill: C.gray }, ge);
      });
      return ge;
    },
    reactor: function (svg, x, t) {
      var gp = h.at(svg, t, { 'data-fx': 'rise', 'data-ms': 420 });
      vessel(gp, x, 200, 32, 230, 16); vessel(gp, x + 40, 250, 32, 180, 16);
      rails(gp, x, 32, [250, 300, 350]); rails(gp, x + 40, 32, [300, 350, 390]);
      E('rect', { x: x + 82, y: 350, width: 46, height: 80, fill: C.light }, gp);
      E('rect', { x: x + 112, y: 350, width: 16, height: 80, fill: C.gray }, gp);
      E('rect', { x: x + 82, y: 350, width: 46, height: 8, fill: C.axis }, gp);
      return gp;
    },
    containers: function (svg, x, t) {
      var gx = h.at(svg, t, { 'data-fx': 'rise', 'data-ms': 420 });
      for (var r = 0; r < 3; r++) for (var c = 0; c < 2; c++) {
        var cx0 = x + c * 58, cy0 = 408 - r * 24;
        E('rect', { x: cx0, y: cy0, width: 54, height: 22, fill: (r + c) % 2 ? C.gray : C.light }, gx);
        for (var k = 1; k < 5; k++) E('line', { x1: cx0 + k * 11, x2: cx0 + k * 11, y1: cy0 + 3, y2: cy0 + 19, stroke: (r + c) % 2 ? C.axis : C.gray, 'stroke-width': 1.5 }, gx);
      }
      return gx;
    }
  };
  function units(s) { return (s.units || []).slice(0, 7).filter(function (u) { return TY[u.type] }).map(function (u) { return Object.assign({}, u, { k: TY[u.type] }) }) }
  ECOM.parts.plantline = function (bd, s, ctx) {
    var svg = ctx.svg(512), U = units(s), bl = s.blocked;
    U.forEach(function (u, i) { var g = FULL[u.type](svg, u.x, 150 + 200 * i);
      if (u.label && u.k.label) T(g, u.x + u.k.label[0], u.k.label[1], u.label, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.sub }) });
    /* 땅 띠: 배가 있으면 그 오른쪽부터 */
    var ship = U.filter(function (u) { return u.type === 'ship' })[0], gx0 = ship ? ship.x + 214 : 0;
    E('rect', { x: gx0, y: 430, width: 1168 - gx0, height: 16, fill: C.line }, svg);
    /* 이웃한 설비 사이 관(배 빼고) */
    var land = U.filter(function (u) { return u.type !== 'ship' });
    for (var i = 0; i + 1 < land.length; i++) {
      var a = land[i], b = land[i + 1], x0 = a.x + a.k.out, x1 = b.x + b.k.in, t = 2050 + i * 350;
      flow(svg, 'M' + x0 + ' 396 H' + (x1 - 6), t); tip(svg, x1 - 4, 396, t + 380);
    }
    /* 흐름 비중 */
    U.forEach(function (u) { if (!u.share || !u.k.share) return;
      var gv = h.at(svg, 1950, { 'data-fx': 'fade', 'data-ms': 300 }), x = u.x + u.k.share[0], y = u.k.share[1];
      T(gv, x, y, u.share.t || '', { 'font-size': 16, fill: C.sub });
      T(gv, x, y + 28, u.share.v || '', { 'font-size': 26, 'font-weight': 700, fill: C.main }) });
    /* 막힌 구간: 갈색 점선 + X + 이름표 */
    if (bl && U[bl.from] && U[bl.to]) {
      var f = U[bl.from], to = U[bl.to], sx = f.x + f.k.out, ex = to.x + (to.k.imp != null ? to.k.imp : to.k.in), xx = sx + 20, lx = Math.max(14, xx - 208);
      E('path', { d: 'M' + sx + ' 412 H' + ex + ' V430', fill: 'none', stroke: C.warn, 'stroke-width': 5, 'stroke-dasharray': '10 8', 'data-at': 3600, 'data-fx': 'draw', 'data-ms': 600 }, svg);
      var gw = h.at(svg, 4200, { 'data-fx': 'pop', 'data-ms': 360 });
      E('circle', { cx: xx, cy: 412, r: 15, fill: '#FFFFFF', stroke: C.warn, 'stroke-width': 3 }, gw);
      E('path', { d: 'M' + (xx - 7) + ' 405 L' + (xx + 7) + ' 419 M' + (xx + 7) + ' 405 L' + (xx - 7) + ' 419', stroke: C.warn, 'stroke-width': 3, 'stroke-linecap': 'round' }, gw);
      var gc = h.at(svg, 4400, { 'data-fx': 'fade', 'data-ms': 320 });
      E('line', { x1: xx, y1: 397, x2: xx, y2: 300, stroke: C.warn, 'stroke-width': 1.5 }, gc);
      if (bl.tag) { E('rect', { x: lx, y: 196, width: 52, height: 26, rx: 6, fill: C.warnsoft }, gc); T(gc, lx + 26, 215, bl.tag, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.warn }) }
      T(gc, lx, 250, bl.t || '', { 'font-size': 18, 'font-weight': 700, fill: C.warn });
      if (bl.s) T(gc, lx, 278, bl.s, { 'font-size': 16, fill: C.sub });
    }
    /* 이름 한 줄(땅 띠 아래) */
    var gl = h.at(svg, 600, { 'data-fx': 'fade', 'data-ms': 320 });
    U.forEach(function (u) { if (!u.t) return; var x = u.nx != null ? u.nx : u.x + u.k.nx;
      T(gl, x, 476, u.t, { 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 700, fill: C.ink });
      if (u.s) T(gl, x, 500, u.s, { 'text-anchor': 'middle', 'font-size': 16, fill: C.mute }) });
    /* 시사점 */
    var im = [].concat(s.impl || []);
    if (im.length) {
      var gi = h.at(svg, 4800, { 'data-fx': 'rise', 'data-ms': 360 });
      E('rect', { x: 690, y: 24, width: 64, height: 28, rx: 6, fill: C.g18 }, gi);
      T(gi, 722, 44, '시사점', { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.dark });
      im.slice(0, 2).forEach(function (t, k) { T(gi, 766, 44 + k * 28, t, { 'font-size': 18, 'font-weight': 700, fill: C.ink }) });
    }
  };

  /* 지도 간지용 줄인 그림: on = 초록으로 칠할 설비 번호 목록. 흰 면 + 회색 선 3 / 이번 구간 = 초록 면(오른쪽 30% 짙게) */
  ECOM.plantMap = function (g, s, on) {
    var U = units(s), isOn = function (i) { return on.indexOf(i) >= 0 };
    function st(o) { return o ? {} : { stroke: C.axis, 'stroke-width': 3, 'stroke-linejoin': 'round' } }
    function V(o, x, y, w, hh, r) {
      var d = 'M' + x + ' ' + (y + hh) + ' V' + (y + r) + ' Q' + x + ' ' + y + ' ' + (x + r) + ' ' + y + ' H' + (x + w - r) + ' Q' + (x + w) + ' ' + y + ' ' + (x + w) + ' ' + (y + r) + ' V' + (y + hh) + ' Z';
      E('path', Object.assign({ d: d, fill: o ? C.g65 : '#FFFFFF' }, st(o)), g);
      if (o) E('rect', { x: x + w * 0.66, y: y + r, width: w * 0.34, height: hh - r, fill: C.main }, g);
    }
    function R(o, x, y, w, hh, dark) { E('rect', Object.assign({ x: x, y: y, width: w, height: hh, 'data-keep': 1, fill: o ? (dark ? C.main : C.g65) : '#FFFFFF' }, st(o)), g) }
    var MONO = {
      ship: function (o, x) { E('path', Object.assign({ d: 'M' + (x + 18) + ' 392 H' + (x + 202) + ' L' + (x + 188) + ' 424 H' + (x + 34) + ' Z', fill: o ? C.g65 : '#FFFFFF' }, st(o)), g); R(o, x + 30, 344, 30, 48) },
      refinery: function (o, x) { V(o, x, 322, 96, 108, 10); V(o, x + 130, 64, 44, 366, 22); V(o, x + 214, 326, 34, 104, 12); V(o, x + 254, 326, 34, 104, 12) },
      furnace: function (o, x) { [16, 48, 80].forEach(function (d) { R(o, x + d, 116, 16, 190, 1) }); R(o, x, 300, 132, 130) },
      spheres: function (o, x) { [x + 34, x + 104].forEach(function (cx) {
        [-24, -8, 8, 24].forEach(function (dx) { E('line', { x1: cx + dx, x2: cx + dx, y1: 360, y2: 430, stroke: o ? C.dark : C.axis, 'stroke-width': 3 }, g) });
        E('circle', Object.assign({ cx: cx, cy: 336, r: 34, fill: o ? C.g65 : '#FFFFFF' }, st(o)), g);
        if (o) E('path', { d: 'M' + (cx + 8) + ' 303 A34 34 0 0 1 ' + (cx + 8) + ' 369 Z', fill: C.main }, g) }) },
      reactor: function (o, x) { V(o, x, 200, 32, 230, 16); V(o, x + 40, 250, 32, 180, 16); R(o, x + 82, 350, 46, 80) },
      containers: function (o, x) { for (var r = 0; r < 3; r++) for (var c = 0; c < 2; c++) R(o, x + c * 58, 408 - r * 24, 54, 22) }
    };
    U.forEach(function (u, i) { MONO[u.type](isOn(i), u.x) });
    E('rect', { x: 0, y: 430, width: 1168, height: 14, fill: C.line }, g);
    var land = [], gray = [], green = [];
    U.forEach(function (u, i) { if (u.type !== 'ship') land.push([u, i]) });
    for (var i = 0; i + 1 < land.length; i++) {
      var a = land[i], b = land[i + 1], d = 'M' + (a[0].x + a[0].k.out) + ' 396 H' + (b[0].x + b[0].k.in - 6);
      gray.push(d); if (isOn(a[1]) || isOn(b[1])) green.push(d);
    }
    if (gray.length) E('path', { d: gray.join(' '), fill: 'none', stroke: C.axis, 'stroke-width': 3 }, g);
    if (green.length) E('path', { d: green.join(' '), fill: 'none', stroke: C.main, 'stroke-width': 5 }, g);
    return U.map(function (u) { return u.nx != null ? u.nx : u.x + u.k.nx });
  };
})();
