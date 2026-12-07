/* 표지 F(정식 부품, cover style 'F') — 비스듬히 겹친 흰 판 표지. 연한 바탕 한 색 위 왼쪽 = 로고, 꼬리 글, 제목 2줄, 부제.
   오른쪽 = 흰 판 두 장을 살짝 기울여 겹침(약한 그림자): 뒤 판 = 덱 대표 숫자의 선 그래프, 앞 판 = 덱 차례(번호 칩 + 꺾인 선).
   쓰는 법: {"kind":"cover", "style":"F", …} 또는 meta.cover 'F'. kind 가 cover 라 제목, 꼬리표, 헤드 점검에서 빠짐.
   title[2줄], sub[줄], kicker(꼬리 글), session, date(없으면 meta), foot.source
   chartTitle, series[{l, v}], big(끝 값 글), ticks[[칸 번호, 글]…]  뒤 판 선 그래프
   partsTitle, parts[이름]  앞 판 장 묶음 3~5 */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  ECOM.covers = ECOM.covers || {};
  ECOM.covers.F = function (el, s, ctx) {
    var m = (ctx.deck && ctx.deck.meta) || {};
    var sv = E('svg', { viewBox: '0 0 1280 720', width: 1280, height: 720, style: 'position:absolute;left:0;top:0' }); el.appendChild(sv);
    E('rect', { x: 0, y: 0, width: 1280, height: 720, fill: '#EEF3F0', 'data-ok': 1 }, sv);
    var lg = document.createElement('div'); lg.style.cssText = 'position:absolute;left:72px;top:56px;height:40px'; lg.innerHTML = ECOM.logo(false); el.appendChild(lg);
    var im = lg.querySelector('img'); if (im) im.style.height = '40px';
    T(sv, 1208, 82, (s.session || m.session || '') + ', ' + (s.date || m.date || ''), { 'text-anchor': 'end', 'font-size': 16, 'font-weight': 700, fill: C.sub });
    var g0 = h.at(sv, 0, { 'data-fx': 'rise', 'data-ms': 500 });
    T(g0, 72, 232, s.kicker || '', { 'font-size': 16, 'font-weight': 700, fill: C.main });
    (s.title || []).forEach(function (t, i) { T(g0, 72, 300 + i * 68, t, { 'font-size': 52, 'font-weight': 800, fill: i ? C.main : C.ink, 'letter-spacing': '-.02em' }) });
    (s.sub || []).forEach(function (t, i) { T(g0, 72, 440 + i * 30, t, { 'font-size': 20, fill: C.sub }) });
    T(g0, 72, 668, '본 자료는 ECOM 멤버의 스터디 용도로만 활용함', { 'font-size': 13, fill: C.mute });
    if (s.foot && s.foot.source) T(sv, 72, 690, '출처: ' + s.foot.source, { 'font-size': 13, fill: C.mute });
    /* 뒤 판: 선 그래프 */
    var SH = 'filter:drop-shadow(0 10px 24px rgba(0,50,35,.10))';
    var gb = E('g', { transform: 'rotate(-4 960 300)', 'data-at': 300, 'data-fx': 'rise', 'data-ms': 520 }, sv), bx = 720, by = 116, bw = 470, bh = 290;
    E('rect', { x: bx, y: by, width: bw, height: bh, rx: 14, fill: '#FFFFFF', style: SH }, gb);
    T(gb, bx + 28, by + 44, s.chartTitle || '', { 'font-size': 16, 'font-weight': 700, fill: C.sub });
    var S = s.series || [], mx = Math.max.apply(null, S.map(function (q) { return q.v })), px = bx + 28, pw = bw - 56, py = by + 90, ph = bh - 140, pts = [];
    S.forEach(function (q, i) { pts.push([px + pw * i / (S.length - 1), py + ph - ph * q.v / mx]) });
    E('path', { d: 'M' + pts.map(function (p) { return p[0].toFixed(1) + ' ' + p[1].toFixed(1) }).join(' L') + ' L' + (px + pw) + ' ' + (py + ph) + ' L' + px + ' ' + (py + ph) + ' Z', fill: C.g08 }, gb);
    E('path', { d: 'M' + pts.map(function (p) { return p[0].toFixed(1) + ' ' + p[1].toFixed(1) }).join(' L'), fill: 'none', stroke: C.main, 'stroke-width': 3 }, gb);
    var lp = pts[pts.length - 1]; E('circle', { cx: lp[0], cy: lp[1], r: 6, fill: C.main, stroke: '#FFFFFF', 'stroke-width': 3 }, gb);
    T(gb, lp[0] - 6, lp[1] - 18, s.big || '', { 'text-anchor': 'end', 'font-size': 36, 'font-weight': 800, fill: C.main });
    (s.ticks || []).forEach(function (t) { T(gb, px + pw * t[0] / (S.length - 1), py + ph + 26, t[1], { 'text-anchor': 'middle', 'font-size': 13, fill: C.mute }) });
    /* 앞 판: 차례 지도 */
    var gf = E('g', { transform: 'rotate(3 900 560)', 'data-at': 700, 'data-fx': 'rise', 'data-ms': 520 }, sv), fx = 640, fy = 446, fw = 500, P = (s.parts || []).slice(0, 5), fh = 66 + P.length * 32;
    E('rect', { x: fx, y: fy, width: fw, height: fh, rx: 14, fill: '#FFFFFF', style: SH }, gf);
    T(gf, fx + 28, fy + 40, s.partsTitle || '', { 'font-size': 16, 'font-weight': 700, fill: C.sub });
    P.forEach(function (t, i) { var y = fy + 70 + i * 32, x = fx + 28 + i * 52;
      E('circle', { cx: x + 10, cy: y - 6, r: 10, fill: i === P.length - 1 ? C.main : C.g18 }, gf);
      T(gf, x + 10, y - 1, String(i + 1), { 'text-anchor': 'middle', 'font-size': 13, 'font-weight': 800, fill: i === P.length - 1 ? '#FFFFFF' : C.dark });
      T(gf, x + 30, y, t, { 'font-size': 18, 'font-weight': 700, fill: C.ink });
      if (i < P.length - 1) E('path', { d: 'M' + (x + 10) + ' ' + (y + 6) + ' V' + (y + 16) + ' H' + (x + 52 + 2), fill: 'none', stroke: C.g40, 'stroke-width': 1.5 }, gf) });
  };
})();
