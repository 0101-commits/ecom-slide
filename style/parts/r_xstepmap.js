/* xstepmap(정식 부품) — 단계별 지도 + 카드. 전면 지도(fullmap zoom)를 그대로 깔고 그 위에 길을 단계별로 나눠 칠함:
   지난 단계 = 진한 초록 실선, 지금 단계 = 갈색 점선(막힘이면 시작점에 X), 남은 단계 = 회색 점선. 아래 왼쪽 단계 리본(모든 장 같은 자리, 지금 칩만 채움),
   빈 땅 위 흰 카드 = 지금 단계 이름과 칩 값. 지도 칸은 fullmap 과 같음(geo{region}, paint, tags).
   legs[{t, at[경도,위도], path[[경도,위도]…]}]  단계 3~5(t = 리본 이름, at = 번호 원 자리, 없으면 시작점)
   now  지금 단계 번호(0부터)   blocked  지금 단계가 막힘(갈색 칩, X)
   card{tag, title, sub, items[[이름, 값, 막힘]…], at[x,y], w}  지금 단계 카드(칩 2~4, 장 좌표) */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  function bbPts(bb) { return { type: 'MultiPoint', coordinates: [bb[0], [bb[1][0], bb[0][1]], bb[1], [bb[0][0], bb[1][1]], [(bb[0][0] + bb[1][0]) / 2, bb[0][1]], [(bb[0][0] + bb[1][0]) / 2, bb[1][1]]] } }
  ECOM.parts.xstepmap = function (bd, s, ctx) {
    ECOM.parts.fullmap(bd, Object.assign({}, s, { form: 'zoom', routes: [], rings: [], card: null, legend: false }), ctx);
    if (!window.d3 || !s._geo) return;
    var proj = d3.geoMercator().fitExtent([[40, 150], [1240, 640]], bbPts(s._geo.bb)), L = s.legs || [], now = s.now || 0;
    var sv = E('svg', { viewBox: '0 0 1280 720', width: 1280, height: 720, style: 'position:absolute;left:0;top:0;pointer-events:none' }); ctx.full().appendChild(sv);
    function D(path) { return 'M' + path.map(function (q) { var p = proj(q); return p[0].toFixed(1) + ' ' + p[1].toFixed(1) }).join(' L') }
    L.forEach(function (lg, i) {
      var done = i < now, cur = i === now, d = D(lg.path), at = 900 + i * 380;
      if (done) { E('path', { d: d, fill: 'none', stroke: '#FFFFFF', 'stroke-width': 9, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'data-at': at, 'data-fx': 'fade' }, sv);
        E('path', { d: d, fill: 'none', stroke: C.main, 'stroke-width': 5, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'data-at': at, 'data-fx': 'draw', 'data-ms': 500 }, sv) }
      else if (cur) E('path', { d: d, fill: 'none', stroke: C.warn, 'stroke-width': 5, 'stroke-dasharray': '10 8', 'stroke-linecap': 'round', 'data-at': at, 'data-fx': 'draw', 'data-ms': 600 }, sv);
      else E('path', { d: d, fill: 'none', stroke: C.axis, 'stroke-width': 3, 'stroke-dasharray': '2 8', 'stroke-linecap': 'round', 'data-at': at, 'data-fx': 'fade' }, sv);
    });
    /* 막힌 곳 표시 = 지금 단계 시작점 */
    if (s.blocked && L[now]) { var bp = proj(L[now].path[0]), gx = E('g', { 'data-at': 1900, 'data-fx': 'zoom' }, sv);
      E('circle', { cx: bp[0], cy: bp[1], r: 17, fill: '#FFFFFF', stroke: C.warn, 'stroke-width': 3 }, gx);
      E('path', { d: 'M' + (bp[0] - 7) + ' ' + (bp[1] - 7) + ' L' + (bp[0] + 7) + ' ' + (bp[1] + 7) + ' M' + (bp[0] + 7) + ' ' + (bp[1] - 7) + ' L' + (bp[0] - 7) + ' ' + (bp[1] + 7), stroke: C.warn, 'stroke-width': 3, 'stroke-linecap': 'round' }, gx) }
    /* 단계 번호 원 = 그 단계 이름 자리(lg.at, 없으면 시작점). 막힌 지금 단계는 X 가 대신함 */
    L.forEach(function (lg, i) { if (s.blocked && i === now) return; var p = proj(lg.at || lg.path[0]), g = E('g', { 'data-at': 1200 + i * 380, 'data-fx': 'fade' }, sv), on = i < now;
      E('circle', { cx: p[0], cy: p[1], r: 13, fill: on ? C.main : '#FFFFFF', stroke: on ? '#FFFFFF' : C.axis, 'stroke-width': 2.5 }, g);
      T(g, p[0], p[1] + 5, String(i + 1), { 'text-anchor': 'middle', 'font-size': 13, 'font-weight': 800, fill: on ? '#FFFFFF' : C.mute }) });
    /* 단계 리본: 아래 왼쪽 같은 자리 */
    var rb = E('g', { 'data-at': 400, 'data-fx': 'fade' }, sv), rx = 56, ry = 632, cw = 186;
    E('line', { x1: rx + 20, x2: rx + cw * (L.length - 1) + 20, y1: ry, y2: ry, stroke: C.axis, 'stroke-width': 1.5 }, rb);
    L.forEach(function (lg, i) { var x = rx + i * cw, cur = i === now, done = i < now, w = h.textW((i + 1) + ' ' + lg.t, 16, true) + 26;
      var fill = cur ? (s.blocked ? C.warn : C.main) : done ? C.g18 : '#FFFFFF', ink = cur ? '#FFFFFF' : done ? C.dark : C.mute;
      E('rect', { x: x, y: ry - 16, width: w, height: 32, rx: 16, fill: fill, stroke: cur || done ? 'none' : C.gray, 'stroke-width': 1.5 }, rb);
      T(rb, x + w / 2, ry + 6, (i + 1) + ' ' + lg.t, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: ink }) });
    /* 카드 */
    var cd = s.card; if (!cd) return;
    var cx = cd.at[0], cy = cd.at[1], W = cd.w || 440, IT = cd.items || [], Hc = 112 + Math.ceil(IT.length / 2) * 74;
    var gc = E('g', { 'data-at': 2300, 'data-fx': 'slide', 'data-dx': 16 }, sv);
    E('rect', { x: cx, y: cy, width: W, height: Hc, rx: 12, fill: '#FFFFFF', style: 'filter:drop-shadow(0 4px 12px rgba(0,40,28,.14))' }, gc);
    var tw = h.textW(cd.tag, 16, true) + 22;
    E('rect', { x: cx + 22, y: cy + 20, width: tw, height: 28, rx: 14, fill: s.blocked ? C.warn : C.main }, gc);
    T(gc, cx + 22 + tw / 2, cy + 40, cd.tag, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: '#FFFFFF' });
    T(gc, cx + 22, cy + 86, cd.title, { 'font-size': 26, 'font-weight': 800, fill: C.ink });
    if (cd.sub) T(gc, cx + 30 + h.textW(cd.title, 26, true), cy + 86, cd.sub, { 'font-size': 16, fill: C.sub });
    IT.forEach(function (q, i) { var c = i % 2, r = Math.floor(i / 2), x = cx + 22 + c * (W - 44) / 2, y = cy + 108 + r * 74, iw = (W - 44) / 2 - 10;
      E('rect', { x: x, y: y, width: iw, height: 62, rx: 8, fill: C.paper }, gc);
      T(gc, x + 14, y + 24, q[0], { 'font-size': 16, fill: C.sub });
      T(gc, x + 14, y + 52, q[1], { 'font-size': 20, 'font-weight': 800, fill: q[2] ? C.warn : C.ink }) });
  };
  ECOM.parts.xstepmap.dark = ['default'];
})();
