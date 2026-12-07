/* xafter(정식 부품) — 지난 판단 → 그 뒤 실제. 지난 발표와 이어질 때 지난 판단이 어떻게 됐는지 보임(1권 S17).
   왼쪽 = 지난 글의 판단(원래 문장 번호 그대로), 오른쪽 = 그 뒤 실제 + 비교쌍 + 판정 꼬리표(맞음, 진행 중, 빗나감), 가운데 = 줄마다 이음선. 아래 진한 띠 = 이번 판단.
   화면 고정 말 = 판정 「맞음, 진행 중, 빗나감」.
   then{d, t}  지난 글 날짜와 이름   now{d, t}  지금 날짜와 이름
   rows[1~3]{no, was, is, pair, st:'hit'|'going'|'miss'}  no 문장 번호, was 지난 판단, is 그 뒤 실제, pair 비교쌍(예 「49 → 53」), st 판정
   impl  이번 판단 한 줄   implTag  띠 오른쪽 꼬리표   implLabel  띠 머리말(기본 「이번 판단」) */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  function W(g, x, y, s, fs, mw, a, lh) { a = a || {}; lh = lh || 1.35; var L = h.wrap(s, fs, mw, +a['font-weight'] >= 700);
    T(g, x, y, L.join('\n'), Object.assign({ 'font-size': fs, lh: lh }, a)); return L.length * fs * lh }
  function pill(g, x, y, s, bg, fg, fs, line) { fs = fs || 16; var w = h.textW(s, fs, true) + 24;
    E('rect', { x: x, y: y, width: w, height: fs + 12, rx: (fs + 12) / 2, fill: line ? '#FFFFFF' : bg, stroke: line ? bg : 'none', 'stroke-width': 1.5 }, g);
    T(g, x + w / 2, y + fs + 1, s, { 'text-anchor': 'middle', 'font-size': fs, 'font-weight': 700, fill: line ? bg : fg }); return w }
  var ST = { hit: ['맞음', C.main, 0], going: ['진행 중', C.g65, 1], miss: ['빗나감', C.warn, 0] };
  ECOM.parts.xafter = function (bd, s, ctx) {
    var svg = ctx.svg(512), LX = 0, LW = 470, RX = 560, RW = 608, Y0 = 56, RH = 126;
    var gh = h.at(svg, 0, { 'data-fx': 'fade' });
    T(gh, LX, 22, s.then.d, { 'font-size': 20, 'font-weight': 800, fill: C.mute }); T(gh, LX + h.textW(s.then.d, 20, true) + 12, 22, s.then.t, { 'font-size': 16, fill: C.mute });
    T(gh, RX, 22, s.now.d, { 'font-size': 20, 'font-weight': 800, fill: C.main }); T(gh, RX + h.textW(s.now.d, 20, true) + 12, 22, s.now.t, { 'font-size': 16, fill: C.sub });
    E('line', { x1: LX, x2: LX + LW, y1: 38, y2: 38, stroke: C.gray, 'stroke-width': 1.5 }, gh);
    E('line', { x1: RX, x2: RX + RW, y1: 38, y2: 38, stroke: C.main, 'stroke-width': 1.5 }, gh);
    s.rows.forEach(function (r, k) {
      var y = Y0 + k * RH, g1 = h.at(svg, 300 + k * 600, { 'data-fx': 'fade' }), st = ST[r.st] || ST.hit;
      /* 지난 판단 */
      E('rect', { x: LX, y: y, width: LW, height: RH - 16, rx: 8, fill: C.paper }, g1);
      T(g1, LX + 20, y + 34, r.no, { 'font-size': 18, 'font-weight': 800, fill: C.mute });
      W(g1, LX + 64, y + 34, r.was, 18, LW - 84, { fill: C.sub }, 1.35);
      /* 이음선 */
      var g2 = h.at(svg, 500 + k * 600, {}), my = y + (RH - 16) / 2;
      E('path', { d: 'M' + (LX + LW + 6) + ' ' + my + ' H' + (RX - 12), stroke: st[1], 'stroke-width': 3, 'stroke-dasharray': r.st === 'going' ? '7 6' : null, 'data-fx': 'draw', 'data-ms': 300 }, g2);
      h.tri(g2, RX - 10, my, false, 8, st[1], { transform: 'rotate(-90 ' + (RX - 10) + ' ' + my + ')' });
      /* 그 뒤 실제 */
      var g3 = h.at(svg, 800 + k * 600, { 'data-fx': 'rise' });
      E('rect', { x: RX, y: y, width: RW, height: RH - 16, rx: 8, fill: '#FFFFFF', stroke: st[1], 'stroke-width': 1.5 }, g3);
      var bw = pill(g3, RX + RW - 20 - (h.textW(st[0], 16, true) + 24), y + 14, st[0], st[1], '#FFFFFF', 16, st[2]);
      W(g3, RX + 20, y + 34, r.is, 18, RW - 60 - bw, { 'font-weight': 700, fill: C.ink }, 1.35);
      if (r.pair) { var pw = h.textW(r.pair, 18, true) + 28;
        E('rect', { x: RX + RW - 20 - pw, y: y + RH - 60, width: pw, height: 32, rx: 6, fill: st[2] ? C.g08 : C.g18 }, g3);
        T(g3, RX + RW - 20 - pw / 2, y + RH - 38, r.pair, { 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 800, fill: C.dark }) }
    });
    if (s.impl) { var gm = h.at(svg, 800 + s.rows.length * 600, { 'data-fx': 'rise' }), iy = Y0 + s.rows.length * RH + 4;
      E('rect', { x: 0, y: iy, width: 1168, height: 50, rx: 8, fill: C.dark }, gm);
      var tw = pill(gm, 16, iy + 11, s.implLabel || '이번 판단', C.main, '#FFFFFF', 16);
      T(gm, 16 + tw + 14, iy + 32, s.impl, { 'font-size': 18, 'font-weight': 700, fill: '#FFFFFF' });
      if (s.implTag) pill(gm, 1168 - 16 - (h.textW(s.implTag, 16, true) + 24), iy + 11, s.implTag, '#FFFFFF', C.dark, 16) }
  };
})();
