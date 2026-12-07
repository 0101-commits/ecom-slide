/* xfan(정식 부품) — 병목 리본 부채. 아주 연한 지도(ECOM.geo 땅 모양을 확대) 위 길목 원 하나에서 리본이 부채로 퍼짐, 리본 굵기 = 값.
   리본 끝에 값과 이름을 직접, 받는 나라는 옅게 칠하고 칩으로 보조 값. 지도 면은 꾸밈(data-ok).
   view{lon:[서, 동], lat:[남, 북]}  보기 범위(없으면 세계)   at[경도,위도], atText[2줄]  길목 자리와 이름
   total, maxW, unit  리본 굵기 기준 합계(100), 가장 굵은 폭(64), 값 뒤 단위(없으면 %)
   ribbons[{v, t, s, tone:'main|mid|gray', path[[경도,위도]…], lab[dx,dy]}]  리본 2~4(lab = 끝 값 이름표를 끌어낼 거리)
   tint[나라 코드]  옅게 칠할 나라   chips[{c, t, dx, dy}], chipTitle  나라 칩 4까지   impl[2줄]  왼쪽 아래 시사점 */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  ECOM.parts.xfan = function (bd, s, ctx) {
    var svg = ctx.svg(512), G = ECOM.geo, V = s.view || { lon: [-180, 180], lat: [-55, 75] }, UN = s.unit != null ? s.unit : "%";
    var cl = (V.lon[0] + V.lon[1]) / 2, a = G.project(V.lon[0], (V.lat[0] + V.lat[1]) / 2), b = G.project(V.lon[1], (V.lat[0] + V.lat[1]) / 2), c0 = G.project(cl, V.lat[1]), c1 = G.project(cl, V.lat[0]);
    var k = Math.min(1168 / (b[0] - a[0]), 512 / (c1[1] - c0[1])), tx = 584 - (a[0] + b[0]) / 2 * k, ty = 256 - (c0[1] + c1[1]) / 2 * k;
    function P(q) { var p = G.project(q[0], q[1]); return [p[0] * k + tx, p[1] * k + ty] }
    var cid = 'xfanclip' + (ECOM.xfanN = (ECOM.xfanN || 0) + 1);   /* 한 덱에 여럿이어도 id 가 겹치지 않게 */
    var cp = E('clipPath', { id: cid }, E('defs', {}, svg)); E('rect', { x: 0, y: 0, width: 1168, height: 512 }, cp);
    var gm = E('g', { 'clip-path': 'url(#' + cid + ')', 'data-ok': 1, 'data-at': 0, 'data-fx': 'fade', 'data-ms': 600 }, svg);
    var gt = E('g', { transform: 'translate(' + tx.toFixed(1) + ' ' + ty.toFixed(1) + ') scale(' + k.toFixed(4) + ')' }, gm);
    E('path', { d: G.land, fill: '#EDF1EF', stroke: '#FFFFFF', 'stroke-width': 1.5, 'vector-effect': 'non-scaling-stroke' }, gt);
    (s.tint || []).forEach(function (iso) { if (G.countries[iso]) E('path', { d: G.countries[iso], fill: C.g08, stroke: '#FFFFFF', 'stroke-width': 1.5, 'vector-effect': 'non-scaling-stroke' }, gt) });
    /* 리본 */
    var tot = s.total || 100, MAXW = s.maxW || 64, o = P(s.at), TONE = { main: C.main, mid: C.g65, gray: C.axis };
    (s.ribbons || []).forEach(function (r, i) {
      var pts = [s.at].concat(r.path).map(P), w = Math.max(5, MAXW * r.v / tot), d = 'M' + pts[0][0] + ' ' + pts[0][1];
      for (var j = 1; j < pts.length; j++) { var p0 = pts[j - 1], p1 = pts[j], mx = (p0[0] + p1[0]) / 2, my = (p0[1] + p1[1]) / 2; d += j === 1 ? ' L' + mx + ' ' + my : ' Q' + p0[0] + ' ' + p0[1] + ' ' + mx + ' ' + my }
      var last = pts[pts.length - 1]; d += ' L' + last[0] + ' ' + last[1];
      var col = TONE[r.tone] || C.main, g = h.at(svg, 600 + i * 350, {});
      E('path', { d: d, fill: 'none', stroke: col, 'stroke-width': w, 'stroke-opacity': .88, 'stroke-linejoin': 'round', 'data-fx': 'draw', 'data-ms': 900, 'data-at': 600 + i * 350, 'data-ok': 1 }, g);
      var pr = pts[pts.length - 2], ang = Math.atan2(last[1] - pr[1], last[0] - pr[0]), hl = w * 0.9 + 8;
      E('path', { d: 'M' + (last[0] + Math.cos(ang) * hl) + ' ' + (last[1] + Math.sin(ang) * hl) + ' L' + (last[0] + Math.cos(ang + 1.75) * (w / 2 + 7)) + ' ' + (last[1] + Math.sin(ang + 1.75) * (w / 2 + 7)) + ' L' + (last[0] + Math.cos(ang - 1.75) * (w / 2 + 7)) + ' ' + (last[1] + Math.sin(ang - 1.75) * (w / 2 + 7)) + ' Z', fill: col, 'fill-opacity': .88, 'data-at': 1400 + i * 350, 'data-fx': 'fade', 'data-ok': 1 }, svg);
      /* 끝 값: 짧은 선으로 끌어냄 */
      var gl = h.at(svg, 1600 + i * 350, { 'data-fx': 'fade', 'data-ms': 320 }), lx = last[0] + r.lab[0], ly = last[1] + r.lab[1], right = r.lab[0] >= 0;
      E('line', { x1: last[0], y1: last[1], x2: lx, y2: ly, stroke: C.sub, 'stroke-width': 1.5 }, gl);
      E('circle', { cx: last[0], cy: last[1], r: 3.5, fill: C.ink }, gl);
      var an = right ? 'start' : 'end', ox2 = right ? 8 : -8;
      T(gl, lx + ox2, ly + 2, r.v + UN, { 'text-anchor': an, 'font-size': 36, 'font-weight': 800, fill: col === C.axis ? C.sub : col, stroke: '#fff', 'stroke-width': 5, 'paint-order': 'stroke' });
      T(gl, lx + ox2, ly + 28, r.t, { 'text-anchor': an, 'font-size': 18, 'font-weight': 700, fill: C.ink, stroke: '#fff', 'stroke-width': 4, 'paint-order': 'stroke' });
      if (r.s) T(gl, lx + ox2, ly + 52, r.s, { 'text-anchor': an, 'font-size': 16, fill: C.sub, stroke: '#fff', 'stroke-width': 4, 'paint-order': 'stroke' });
    });
    /* 길목 원 */
    var gc = h.at(svg, 300, { 'data-fx': 'zoom', 'data-ms': 360 });
    E('circle', { cx: o[0], cy: o[1], r: 30, fill: '#FFFFFF', 'fill-opacity': .75, stroke: C.dark, 'stroke-width': 3, 'stroke-dasharray': '5 5' }, gc);
    (s.atText || []).forEach(function (t, i) { T(gc, o[0] - 4, o[1] - 70 + i * 28, t, { 'text-anchor': 'middle', 'font-size': i ? 16 : 20, 'font-weight': i ? 600 : 800, fill: i ? C.sub : C.ink, stroke: '#fff', 'stroke-width': 4, 'paint-order': 'stroke' }) });
    /* 나라 칩 */
    (s.chips || []).forEach(function (q, i) { var p = P(G.anchor[G.names[q.c]] || [0, 0]), g = h.at(svg, 2600 + i * 120, { 'data-fx': 'fade' }), x = p[0] + (q.dx || 0), y = p[1] + (q.dy || 0);
      var t1 = q.c, t2 = q.t, w = Math.max(h.textW(t1, 16, true), h.textW(t2, 16, false)) + 22;
      E('rect', { x: x - w / 2, y: y - 22, width: w, height: 50, rx: 6, fill: '#FFFFFF', stroke: C.line, 'stroke-width': 1.5 }, g);
      T(g, x, y - 2, t1, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 800, fill: C.ink });
      T(g, x, y + 20, t2, { 'text-anchor': 'middle', 'font-size': 16, fill: C.main, 'font-weight': 700 }) });
    if (s.chipTitle) { var gt2 = h.at(svg, 2500, { 'data-fx': 'fade' }); T(gt2, 1168, 24, s.chipTitle, { 'text-anchor': 'end', 'font-size': 16, 'font-weight': 700, fill: C.sub }) }
    if (s.impl) { var gi = h.at(svg, 3000, { 'data-fx': 'rise' }), iw = 480;
      E('rect', { x: 0, y: 424, width: iw, height: 84, rx: 10, fill: '#FFFFFF', stroke: C.line, 'stroke-width': 1.5 }, gi);
      E('rect', { x: 16, y: 440, width: 64, height: 28, rx: 6, fill: C.g18 }, gi);
      T(gi, 48, 460, '시사점', { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.dark });
      s.impl.forEach(function (t, i) { T(gi, 92, 460 + i * 28, t, { 'font-size': 18, 'font-weight': 700, fill: C.ink }) }) }
  };
})();
