/* fundloop(13판 정식 부품, CW49 판 6 44장 파생 부품에서 올림 12.01) — 평면 순환 관계도 : 회사 칸을 닫힌 고리로 놓고 직각 연결선마다 번호, 이름, 금액을 닮. 점선 = 보도, MOU 단계. 칸 안 작은 비교 막대
   nodes[{id,x,y,w,h,tone:'strong|soft|warn',align:'c|l',title,sub,sub2,bars:{cap,max,items:[{label,v,text,tone}]},foot}] (본문 1168×512 좌표)
   edges[{from,to,kind:'money|dash',t(ms),pts:[[x,y]…](가로, 세로 마디만),n,text,tag,sub,lx,ly(이름 첫 줄 글자 바닥),anchor:'middle|start|end'}]
   center{x,y,title,sub[]} · legend{x,y,items:[{kind,text}]} · tips */
(function () {
'use strict';
var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
var HALO = { stroke: '#fff', 'stroke-width': 5, 'paint-order': 'stroke', 'stroke-linejoin': 'round' };
function tx(p, x, y, s, a) { return T(p, x, y, s, Object.assign({}, HALO, a)) }
function head(p, x, y, dx, dy, col, s) { var L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L, bx = x - ux * s * 1.6, by = y - uy * s * 1.6;
  E('path', { d: 'M' + x + ' ' + y + ' L' + (bx - uy * s) + ' ' + (by + ux * s) + ' L' + (bx + uy * s) + ' ' + (by - ux * s) + ' Z', fill: col }, p) }
ECOM.parts.fundloop = function (bd, s, ctx) {
  var svg = ctx.svg(512), nodes = s.nodes || [], edges = s.edges || [];
  /* 칸 */
  nodes.forEach(function (n, i) {
    var g = h.at(svg, i * 110, { 'data-fx': 'rise', 'data-ms': 380, 'data-key': n.title }), st = n.tone === 'strong', wn = n.tone === 'warn';
    E('rect', { x: n.x, y: n.y, width: n.w, height: n.h, rx: 6, fill: st ? C.dark : wn ? C.warnsoft : C.g08, stroke: wn ? C.warn : 'none', 'stroke-width': wn ? 1.5 : null }, g);
    var left = n.align === 'l', cx = left ? n.x + 22 : n.x + n.w / 2, an = left ? 'start' : 'middle', iw = n.w - 44;
    var wl = function (s) { return s ? String(s).split('\n').reduce(function (o, p) { return o.concat(h.wrap(p, 16, iw)) }, []) : [] };
    var subL = wl(n.sub), sub2L = wl(n.sub2), footL = wl(n.foot);
    var bodyH = 26 + (subL.length ? 8 + subL.length * 22 : 0) + (sub2L.length ? 4 + sub2L.length * 22 : 0);
    var barH = n.bars ? 30 + (n.bars.items || []).length * 34 : 0, fH = footL.length ? 10 + footL.length * 22 : 0;
    var y = left ? n.y + 36 : n.y + (n.h - bodyH - barH - fH) / 2 + 22;
    T(g, cx, y, n.title, { 'text-anchor': an, 'font-size': 20, 'font-weight': 700, fill: st ? '#fff' : wn ? C.warn : C.ink });
    y += 8; subL.forEach(function (l) { y += 22; T(g, cx, y, l, { 'text-anchor': an, 'font-size': 16, fill: st ? C.on : C.sub }) });
    if (sub2L.length) { y += 4; sub2L.forEach(function (l) { y += 22; T(g, cx, y, l, { 'text-anchor': an, 'font-size': 16, fill: st ? C.on : C.mute }) }) }
    if (n.bars) { var b = n.bars, bx = n.x + 78, bw = n.w - 78 - 110, mx = b.max || 1;
      y += 34; T(g, n.x + 22, y, b.cap || '', { 'font-size': 13, 'font-weight': 700, fill: C.mute });
      (b.items || []).forEach(function (it, k) { var yy = y + 12 + k * 34, w = Math.max(4, bw * it.v / mx), bc = it.tone === 'warn' ? C.warn : C.gray, gb = h.at(svg, 2900 + k * 160, { 'data-fx': 'fade', 'data-ms': 300 });
        T(gb, n.x + 22, yy + 17, it.label, { 'font-size': 16, fill: C.sub });
        E('rect', { x: bx, y: yy, width: w, height: 22, rx: 2, fill: bc, 'data-at': 2900 + k * 160, 'data-fx': 'growx', 'data-ms': 520 }, svg);
        T(gb, bx + w + 10, yy + 17, it.text, { 'font-size': 16, 'font-weight': 700, fill: it.tone === 'warn' ? C.warn : C.sub }) });
      y += 12 + (b.items || []).length * 34 }
    if (footL.length) { y += 8; footL.forEach(function (l) { y += 22; T(g, cx, y, l, { 'text-anchor': an, 'font-size': 16, fill: C.ink }) }) }
  });
  /* 고리 가운데 이름 */
  if (s.center) { var c = s.center, gc = h.at(svg, 2200, { 'data-fx': 'pop', 'data-ms': 380 }), r = 15, ax = c.x, ay = c.y - 36;
    E('path', { d: 'M' + (ax + r) + ' ' + ay + ' A' + r + ' ' + r + ' 0 1 1 ' + ax + ' ' + (ay - r), fill: 'none', stroke: C.main, 'stroke-width': 3 }, gc);
    head(gc, ax, ay - r, 1, 0, C.main, 5);
    T(gc, c.x, c.y, c.title, { 'text-anchor': 'middle', 'font-size': 20, 'font-weight': 700, fill: C.main });
    (c.sub || []).forEach(function (l, k) { T(gc, c.x, c.y + 26 + k * 22, l, { 'text-anchor': 'middle', 'font-size': 16, fill: C.sub }) }) }
  /* 연결선 */
  edges.forEach(function (e, i) { var P = e.pts || [], dsh = e.kind === 'dash', col = dsh ? C.cmp : C.main, t = e.t != null ? e.t : 500 + i * 500; if (P.length < 2) return;
    var a = P[0], z = P[P.length - 1], y1 = P[P.length - 2];
    E('path', { d: h.orthoD(a, z, P.slice(1, -1), 10), fill: 'none', stroke: col, 'stroke-width': dsh ? 1.5 : 3, 'stroke-dasharray': dsh ? '6 5' : null, 'stroke-linejoin': 'round', 'data-at': t, 'data-fx': dsh ? 'fade' : 'draw', 'data-ms': dsh ? 380 : 620 }, svg);
    var gh = h.at(svg, t + (dsh ? 200 : 560), { 'data-fx': 'fade', 'data-ms': 200 }); head(gh, z[0], z[1], z[0] - y1[0], z[1] - y1[1], col, dsh ? 5 : 6.5);
    var gl = h.at(svg, t + (dsh ? 260 : 420), { 'data-fx': 'fade', 'data-ms': 320, 'data-key': e.text });
    var an = e.anchor || 'middle', nb = e.n ? 28 : 0, tw = h.textW(e.text || '', 16, true) + nb, x0 = an === 'middle' ? e.lx - tw / 2 : an === 'end' ? e.lx - tw : e.lx;
    if (e.n) { E('circle', { cx: x0 + 11, cy: e.ly - 6, r: 11, fill: C.dark }, gl); T(gl, x0 + 11, e.ly - 1.5, e.n, { 'text-anchor': 'middle', 'font-size': 13, 'font-weight': 700, fill: '#fff' }) }
    tx(gl, x0 + nb, e.ly, e.text || '', { 'font-size': 16, 'font-weight': 700, fill: dsh ? C.sub : C.dark });
    if (e.sub || e.tag) { var tg = e.tag ? h.textW(e.tag, 13, true) + 16 : 0, sw = h.textW(e.sub || '', 16) + (tg ? tg + 6 : 0), sx = an === 'middle' ? e.lx - sw / 2 : an === 'end' ? e.lx - sw : e.lx, sy = e.ly + (e.sdy || 30);
      if (tg) { E('rect', { x: sx, y: sy - 15, width: tg, height: 20, rx: 10, fill: '#fff', stroke: C.cmp, 'stroke-width': 1.5 }, gl); T(gl, sx + tg / 2, sy, e.tag, { 'text-anchor': 'middle', 'font-size': 13, 'font-weight': 700, fill: C.cmp }) }
      if (e.sub) tx(gl, sx + (tg ? tg + 6 : 0), sy, e.sub, { 'font-size': 16, fill: C.sub }) } });
  /* 범례 */
  if (s.legend) { var lg = s.legend, gL = h.at(svg, 0, { 'data-fx': 'fade' }), ly = lg.y;
    (lg.items || []).forEach(function (it, k) { var dsh = it.kind === 'dash', yy = ly + k * 24;
      E('line', { x1: lg.x, x2: lg.x + 30, y1: yy - 5, y2: yy - 5, stroke: dsh ? C.cmp : C.main, 'stroke-width': dsh ? 1.5 : 3, 'stroke-dasharray': dsh ? '6 5' : null }, gL);
      T(gL, lg.x + 40, yy, it.text, { 'font-size': 13, fill: C.sub }) }) }
};
})();
