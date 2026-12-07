/* xzones(정식 부품) — 3구역 점선 상자 + 강조 칸. 가로 3칸 점선 상자(단계 또는 주체), 굵은 흐름선이 칸마다 그림 하나를 거쳐 오른쪽 목표로.
   못 갖춘 칸만 칠함(갈색), 나머지는 흰 칸 + 회색 점선. 한 칸이라도 못 갖추면 목표 앞 선이 갈색 점선 + X, 다 갖추면 초록 화살. 칸 밖에서 들어오는 화살(위)로 의존을 보임.
   아이콘 그림은 꾸밈 면(data-ok, 뜻 표시 점검에서 뺌).
   zones[{tag, title, icon:'design|fab|stack', lines[], ok, okText}]  구역 3(icon: design 칩 도면, fab 공장, stack 쌓은 칩)
   inputs[{zone, t, s, blocked}]  밖에서 들어오는 것   goal{tag, t, s[]}  목표 칸   impl  시사점 한 줄 */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  function icon(g, k, cx, cy, on) {
    var a = on ? C.warn : C.main, l = on ? '#E9D5CB' : C.g18; g = h.E('g', { 'data-ok': 1 }, g);
    if (k === 'design') {
      E('rect', { x: cx - 38, y: cy - 38, width: 76, height: 76, rx: 6, fill: l }, g);
      E('rect', { x: cx - 24, y: cy - 24, width: 48, height: 48, rx: 3, fill: a }, g);
      for (var i = -2; i <= 2; i++) { E('line', { x1: cx + i * 12, x2: cx + i * 12, y1: cy - 50, y2: cy - 40, stroke: C.axis, 'stroke-width': 3 }, g); E('line', { x1: cx + i * 12, x2: cx + i * 12, y1: cy + 40, y2: cy + 50, stroke: C.axis, 'stroke-width': 3 }, g);
        E('line', { y1: cy + i * 12, y2: cy + i * 12, x1: cx - 50, x2: cx - 40, stroke: C.axis, 'stroke-width': 3 }, g); E('line', { y1: cy + i * 12, y2: cy + i * 12, x1: cx + 40, x2: cx + 50, stroke: C.axis, 'stroke-width': 3 }, g) }
      for (var q = -1; q <= 1; q++) { E('line', { x1: cx - 16, x2: cx + 16, y1: cy + q * 10, y2: cy + q * 10, stroke: '#FFFFFF', 'stroke-width': 1.5 }, g); E('line', { y1: cy - 16, y2: cy + 16, x1: cx + q * 10, x2: cx + q * 10, stroke: '#FFFFFF', 'stroke-width': 1.5 }, g) }
    } else if (k === 'fab') {
      E('path', { d: 'M' + (cx - 58) + ' ' + (cy + 40) + ' V' + (cy - 6) + ' L' + (cx - 30) + ' ' + (cy - 26) + ' V' + (cy - 6) + ' L' + (cx - 2) + ' ' + (cy - 26) + ' V' + (cy - 6) + ' L' + (cx + 26) + ' ' + (cy - 26) + ' V' + (cy - 6) + ' L' + (cx + 58) + ' ' + (cy - 6) + ' V' + (cy + 40) + ' Z', fill: l }, g);
      E('rect', { x: cx + 26, y: cy - 6, width: 32, height: 46, fill: C.gray }, g);
      E('rect', { x: cx + 34, y: cy - 52, width: 12, height: 46, fill: C.gray }, g);
      E('circle', { cx: cx - 18, cy: cy + 16, r: 18, fill: a }, g);
      E('path', { d: 'M' + (cx - 30) + ' ' + (cy + 16) + ' H' + (cx - 6) + ' M' + (cx - 18) + ' ' + (cy + 4) + ' V' + (cy + 28), stroke: '#FFFFFF', 'stroke-width': 1.5 }, g);
    } else {
      for (var j = 0; j < 5; j++) E('rect', { x: cx - 2, y: cy + 22 - j * 13, width: 52, height: 10, rx: 2, fill: j === 4 ? a : (j % 2 ? l : C.gray) }, g);
      E('rect', { x: cx - 6, y: cy + 34, width: 60, height: 8, rx: 2, fill: C.axis }, g);
      E('rect', { x: cx - 62, y: cy - 22, width: 48, height: 64, rx: 4, fill: l }, g);
      E('rect', { x: cx - 26, y: cy - 22, width: 12, height: 64, fill: C.gray }, g);
      E('rect', { x: cx - 54, y: cy - 10, width: 22, height: 16, rx: 2, fill: a }, g);
    }
  }
  ECOM.parts.xzones = function (bd, s, ctx) {
    var svg = ctx.svg(512), Z = (s.zones || []).slice(0, 3), ZW = 300, GAP = 26, ZT = 92, ZB = 412, LY = 232, IN = s.inputs || [];
    Z.forEach(function (z, i) {
      var x = i * (ZW + GAP), bad = !z.ok, g = h.at(svg, i * 260, { 'data-fx': 'fade', 'data-ms': 360 });
      E('rect', { x: x + 1.5, y: ZT, width: ZW - 3, height: ZB - ZT, rx: 10, fill: bad ? C.warnsoft : '#FFFFFF', stroke: bad ? C.warn : C.axis, 'stroke-width': 3, 'stroke-dasharray': '8 7' }, g);
      T(g, x + 22, ZT + 36, z.tag, { 'font-size': 16, 'font-weight': 700, fill: bad ? C.warn : C.mute });
      T(g, x + 22, ZT + 66, z.title, { 'font-size': 26, 'font-weight': 800, fill: C.ink });
      var cw = h.textW(z.okText, 16, true) + 24;
      E('rect', { x: x + ZW - 22 - cw, y: ZT + 18, width: cw, height: 28, rx: 14, fill: bad ? C.warn : C.main }, g);
      T(g, x + ZW - 22 - cw / 2, ZT + 38, z.okText, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: '#FFFFFF' });
      E('circle', { cx: x + ZW / 2, cy: LY, r: 62, fill: '#FFFFFF' }, g);
      icon(g, z.icon, x + ZW / 2, LY, bad);
      (z.lines || []).forEach(function (t, k) { T(g, x + 22, LY + 104 + k * 28, t, { 'font-size': k ? 16 : 18, 'font-weight': k ? 400 : 700, fill: k ? C.sub : C.ink }) });
    });
    /* 흐름선: 칸 사이를 잇고 마지막은 목표 앞에서 막힘 */
    var gl = h.at(svg, 900, {});
    for (var i = 0; i < Z.length - 1; i++) {
      var x1 = i * (ZW + GAP) + ZW / 2 + 66, x2 = (i + 1) * (ZW + GAP) + ZW / 2 - 66;
      E('path', { d: 'M' + x1 + ' ' + LY + ' H' + (x2 - 4), stroke: C.main, 'stroke-width': 5, 'data-at': 900 + i * 300, 'data-fx': 'draw', 'data-ms': 360 }, gl);
      h.tri(gl, x2 - 2, LY, false, 9, C.main, { transform: 'rotate(-90 ' + (x2 - 2) + ' ' + LY + ')', 'data-at': 1200 + i * 300, 'data-fx': 'fade' });
    }
    var lx = (Z.length - 1) * (ZW + GAP) + ZW / 2 + 66, gx = Z.length * (ZW + GAP) + 6;
    var allOk = Z.every(function (z) { return z.ok });
    if (allOk) { E('path', { d: 'M' + lx + ' ' + LY + ' H' + (gx - 12), stroke: C.main, 'stroke-width': 5, 'data-at': 1600, 'data-fx': 'draw', 'data-ms': 400 }, gl); h.tri(gl, gx - 10, LY, false, 9, C.main, { transform: 'rotate(-90 ' + (gx - 10) + ' ' + LY + ')', 'data-at': 1900, 'data-fx': 'fade' }) }
    else E('path', { d: 'M' + lx + ' ' + LY + ' H' + (gx - 8), stroke: C.warn, 'stroke-width': 5, 'stroke-dasharray': '10 8', 'data-at': 1600, 'data-fx': 'draw', 'data-ms': 400 }, gl);
    var gxx = h.at(svg, 1900, { 'data-fx': 'pop' }), mx = lx + (gx - lx) / 2 + 4;
    if (!allOk) {
    E('circle', { cx: mx, cy: LY, r: 15, fill: '#FFFFFF', stroke: C.warn, 'stroke-width': 3 }, gxx);
    E('path', { d: 'M' + (mx - 7) + ' ' + (LY - 7) + ' L' + (mx + 7) + ' ' + (LY + 7) + ' M' + (mx + 7) + ' ' + (LY - 7) + ' L' + (mx - 7) + ' ' + (LY + 7), stroke: C.warn, 'stroke-width': 3, 'stroke-linecap': 'round' }, gxx);
    }
    /* 목표 */
    if (s.goal) { var gg = h.at(svg, 2000, { 'data-fx': 'rise' }), gw = 1168 - gx;
      E('rect', { x: gx, y: LY - 74, width: gw, height: 148, rx: 10, fill: C.paper }, gg);
      if (s.goal.tag) T(gg, gx + gw / 2, LY - 34, s.goal.tag, { 'text-anchor': 'middle', 'font-size': 16, fill: C.mute });
      T(gg, gx + gw / 2, LY + 2, s.goal.t, { 'text-anchor': 'middle', 'font-size': 20, 'font-weight': 800, fill: C.ink });
      (s.goal.s || []).forEach(function (t, k) { T(gg, gx + gw / 2, LY + 32 + k * 24, t, { 'text-anchor': 'middle', 'font-size': 16, fill: C.sub }) }) }
    /* 칸 밖에서 들어오는 수입(위) */
    IN.forEach(function (q, k) {
      var zx = q.zone * (ZW + GAP), x = zx + 70 + k * 150, gi = h.at(svg, 2300 + k * 200, { 'data-fx': 'fade' });
      T(gi, x, 18, q.t, { 'font-size': 18, 'font-weight': 700, fill: q.blocked ? C.warn : C.ink });
      T(gi, x, 42, q.s, { 'font-size': 16, fill: C.sub });
      E('path', { d: 'M' + (x + 20) + ' 52 V' + (ZT + 82), stroke: q.blocked ? C.warn : C.axis, 'stroke-width': 3, 'stroke-dasharray': q.blocked ? '6 6' : null }, gi);
      h.tri(gi, x + 20, ZT + 86, false, 8, q.blocked ? C.warn : C.axis);
    });
    if (s.impl) { var gm = h.at(svg, 2800, { 'data-fx': 'rise' });
      E('rect', { x: 0, y: 450, width: 64, height: 28, rx: 6, fill: C.g18 }, gm);
      T(gm, 32, 470, '시사점', { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.dark });
      T(gm, 80, 471, s.impl, { 'font-size': 18, 'font-weight': 700, fill: C.ink }) }
  };
})();
