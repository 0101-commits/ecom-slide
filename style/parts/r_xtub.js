/* xtub(정식 부품) — 비유 그림: 그릇과 흐름(욕조와 수도꼭지). 쌓인 양(탱크), 들어오는 길(수도꼭지), 물높이, 빠지는 길(배수구), 탈이 나는 선을 한 그림에 둠.
   이름표는 「비유 = 표준 용어」 꼴로 쓰고(S13), 헤드와 읽는 법 제목은 표준 용어. 단순 비유만 있는 장은 부록(S10), 그림은 전제나 구조 장 안에 둔다.
   tank{t, a, b, al, bl, s}  탱크 이름표, a = 이전 값, b = 지금 값(수위 비율 b/a), al = a 값 글, bl = b 값 글, s = 시점 글
   tap{t, s}  수도꼭지 이름표(t 비유, s 표준 용어 풀이)   level{t, line}  물높이 이름, line = 탈이 나는 선 글   drain{t, s}  배수구 이름표
   rows[3]{n, s}  읽는 법 세 줄(정확히 3)(n 비유 → 실제 한 말, s 설명, 셋째 줄은 갈색)   readTitle  오른쪽 제목(기본 「읽는 법」)   impl  시사점 한 줄 */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  function tag(g, x, y, a, b, col, anchor) { var w = h.textW(a, 16, true) + h.textW(b, 16) + 30, x0 = anchor === 'end' ? x - w : x;
    E('rect', { x: x0, y: y, width: w, height: 30, rx: 6, fill: '#FFFFFF', stroke: col || C.axis, 'stroke-width': 1.5 }, g);
    T(g, x0 + 10, y + 21, a, { 'font-size': 16, 'font-weight': 700, fill: col || C.ink }); T(g, x0 + 18 + h.textW(a, 16, true), y + 21, b, { 'font-size': 16, fill: C.sub }); return w }
  ECOM.parts.xtub = function (bd, s, ctx) {
    var svg = ctx.svg(512), g = h.at(svg, 0, { 'data-fx': 'fade', 'data-ok': 1 });
    /* 탱크(역레포 잔고): 두 시점 수위 */
    var tx = 20, ty = 40, tw = 150, th = 190, k = s.tank.b / s.tank.a;
    E('rect', { x: tx, y: ty, width: tw, height: th, rx: 8, fill: '#FFFFFF', stroke: C.cmp, 'stroke-width': 3 }, g);
    E('rect', { x: tx + 4, y: ty + 4, width: tw - 8, height: th - 8, fill: C.light }, g);
    var fh = (th - 8) * k; E('rect', { x: tx + 4, y: ty + th - 4 - fh, width: tw - 8, height: fh, fill: C.g65 }, g);
    E('line', { x1: tx - 10, x2: tx + tw + 10, y1: ty + 4, y2: ty + 4, stroke: C.mute, 'stroke-width': 1.5, 'stroke-dasharray': '5 4' }, g);
    T(g, tx + tw / 2, ty - 12, s.tank.t, { 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 800, fill: C.ink });
    T(g, tx + tw / 2, ty + 34, s.tank.al, { 'text-anchor': 'middle', 'font-size': 16, fill: C.mute });
    T(g, tx + tw / 2, ty + th - 14 - fh, s.tank.bl, { 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 800, fill: C.dark });
    T(g, tx + tw / 2, ty + th + 26, s.tank.s, { 'text-anchor': 'middle', 'font-size': 16, fill: C.sub });
    /* 관과 수도꼭지 */
    var px = tx + tw, py = ty + th - 30;
    E('path', { d: 'M' + px + ' ' + py + ' H' + (px + 70) + ' V' + (ty + 10) + ' H' + (px + 150) + ' V' + (ty + 40), fill: 'none', stroke: C.cmp, 'stroke-width': 8, 'stroke-linejoin': 'round' }, g);
    E('rect', { x: px + 138, y: ty + 36, width: 24, height: 14, rx: 3, fill: C.cmp }, g);
    var sx = px + 150, wtop = 250, gs = h.at(svg, 600, { 'data-fx': 'fade' });
    E('rect', { x: sx - 5, y: ty + 50, width: 10, height: wtop - ty - 50, fill: C.g40 }, gs);
    tag(gs, sx + 18, ty + 52, s.tap.t, s.tap.s, C.main);
    /* 욕조 */
    var bx = 250, bw = 360, by = 210, bh = 200, lv = 268, gb = h.at(svg, 300, { 'data-ok': 1 });
    E('path', { d: 'M' + bx + ' ' + by + ' V' + (by + bh - 30) + ' Q' + bx + ' ' + (by + bh) + ' ' + (bx + 30) + ' ' + (by + bh) + ' H' + (bx + bw - 30) + ' Q' + (bx + bw) + ' ' + (by + bh) + ' ' + (bx + bw) + ' ' + (by + bh - 30) + ' V' + by, fill: '#FFFFFF', stroke: C.cmp, 'stroke-width': 5 }, gb);
    E('path', { d: 'M' + (bx + 3) + ' ' + lv + ' H' + (bx + bw - 3) + ' V' + (by + bh - 30) + ' Q' + (bx + bw - 3) + ' ' + (by + bh - 3) + ' ' + (bx + bw - 30) + ' ' + (by + bh - 3) + ' H' + (bx + 30) + ' Q' + (bx + 3) + ' ' + (by + bh - 3) + ' ' + (bx + 3) + ' ' + (by + bh - 30) + ' Z', fill: C.g18 }, gb);
    var ln = by + bh - 62; E('line', { x1: bx - 14, x2: bx + bw + 14, y1: ln, y2: ln, stroke: C.warn, 'stroke-width': 3, 'stroke-dasharray': '8 6' }, gb);
    T(gb, bx + bw / 2, lv + 34, s.level.t, { 'text-anchor': 'middle', 'font-size': 20, 'font-weight': 800, fill: C.dark });
    T(gb, bx + bw / 2, ln - 10, s.level.line, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.ink });
    /* 배수구 */
    var dx = bx + bw - 60, gd = h.at(svg, 900, { 'data-fx': 'fade' });
    E('rect', { x: dx - 10, y: by + bh, width: 20, height: 40, fill: C.cmp }, gd);
    E('path', { d: 'M' + dx + ' ' + (by + bh + 44) + ' V' + (by + bh + 70), stroke: C.warn, 'stroke-width': 5 }, gd);
    h.tri(gd, dx, by + bh + 76, false, 9, C.warn, {});
    tag(gd, dx - 24, by + bh + 50, s.drain.t, s.drain.s, C.warn, 'end');
    /* 오른쪽: 읽는 법 */
    var RX = 700, RW = 468, gr = h.at(svg, 1300, { 'data-fx': 'rise' });
    T(gr, RX, 22, s.readTitle || '읽는 법', { 'font-size': 18, 'font-weight': 800, fill: C.mute });
    s.rows.forEach(function (r, i) { var y = 44 + i * 118, gi = h.at(svg, 1500 + i * 300, { 'data-fx': 'rise' });
      E('rect', { x: RX, y: y, width: RW, height: 104, rx: 8, fill: i === 2 ? C.warnsoft : C.paper }, gi);
      T(gi, RX + 20, y + 34, r.n, { 'font-size': 20, 'font-weight': 800, fill: i === 2 ? C.warn : C.ink });
      var L = h.wrap(r.s, 16, RW - 40); T(gi, RX + 20, y + 62, L.join('\n'), { 'font-size': 16, fill: C.sub, lh: 1.4 }) });
    if (s.impl) { var gm = h.at(svg, 2600, { 'data-fx': 'rise' });
      E('rect', { x: RX, y: 410, width: 64, height: 28, rx: 6, fill: C.g18 }, gm); T(gm, RX + 32, 430, '시사점', { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.dark });
      var L2 = h.wrap(s.impl, 18, RW - 80, true); T(gm, RX + 78, 431, L2.join('\n'), { 'font-size': 18, 'font-weight': 700, fill: C.ink, lh: 1.35 }) }
  };
})();
