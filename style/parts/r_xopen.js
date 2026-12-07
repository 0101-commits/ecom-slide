/* xopen(정식 부품) — 열기 판. 사건 한 줄이 중심: 왼쪽 = 날짜 도장 + 발표 주체 + 사건 한 줄 + 원문 한 구절, 오른쪽 = 사건이 겨눈 대상 그림(겨눈 것만 점선 상자에 칠함),
   아래 진한 띠 = 이 장이 남기는 물음(다음 장이 받음). 열기 장에서 「오늘 볼 순서」 목록 대신 쓴다(1권 S04).
   date  사건 날짜 도장   who  발표 주체 칩   event  사건 한 줄(26px, 2~3줄)
   quote{t, label}  원문 한 구절과 머리말(없으면 칸을 안 그림, label 기본 「원문」)
   parent{t, s}  겨눈 대상의 위 단계(상자 하나)   group{t, tag, items[{n, s}], foot}  겨눈 묶음(점선 상자, 항목 1~5)
   next  남기는 물음 한 줄(없으면 띠를 안 그림)   nextTag  띠 머리말(기본 「다음 물음」) */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  function W(g, x, y, s, fs, mw, a, lh) { a = a || {}; lh = lh || 1.35; var L = h.wrap(s, fs, mw, +a['font-weight'] >= 700);
    T(g, x, y, L.join('\n'), Object.assign({ 'font-size': fs, lh: lh }, a)); return L.length * fs * lh }
  function pill(g, x, y, s, bg, fg, fs) { fs = fs || 16; var w = h.textW(s, fs, true) + 24;
    E('rect', { x: x, y: y, width: w, height: fs + 12, rx: (fs + 12) / 2, fill: bg }, g);
    T(g, x + w / 2, y + fs + 1, s, { 'text-anchor': 'middle', 'font-size': fs, 'font-weight': 700, fill: fg }); return w }
  ECOM.parts.xopen = function (bd, s, ctx) {
    var svg = ctx.svg(512), LW = 520;
    /* 왼쪽: 날짜 도장, 주체, 사건 한 줄 */
    var gl = h.at(svg, 0, { 'data-fx': 'fade', 'data-ms': 360 });
    T(gl, 0, 44, s.date, { 'font-size': 36, 'font-weight': 800, fill: C.main });
    pill(gl, h.textW(s.date, 36, true) + 18, 18, s.who, C.paper, C.sub, 16);
    var y = 96 + W(gl, 0, 96, s.event, 26, LW, { 'font-weight': 800, fill: C.ink }, 1.3);
    /* 원문 한 구절 */
    if (s.quote) { var gq = h.at(svg, 500, { 'data-fx': 'rise' }), qy = y + 10;
      var L = h.wrap(s.quote.t, 20, LW - 48, false), qh = Math.max(L.length * 20 * 1.5 + 64, 420 - qy);
      E('rect', { x: 0, y: qy, width: LW, height: qh, rx: 8, fill: C.paper }, gq);
      E('rect', { x: 0, y: qy, width: 5, height: qh, fill: C.axis }, gq);
      T(gq, 24, qy + 34, s.quote.label || '원문', { 'font-size': 16, 'font-weight': 700, fill: C.mute });
      T(gq, 24, qy + 66, L.join('\n'), { 'font-size': 18, fill: C.sub, lh: 1.45 });
    }
    /* 오른쪽: 겨눈 대상 */
    var RX = 600, RW = 568, gr = h.at(svg, 900, { 'data-fx': 'fade', 'data-ms': 400 });
    var px = RX + RW / 2, pw = 300;
    E('rect', { x: px - pw / 2, y: 0, width: pw, height: 72, rx: 10, fill: '#FFFFFF', stroke: C.axis, 'stroke-width': 1.5 }, gr);
    T(gr, px, 30, s.parent.t, { 'text-anchor': 'middle', 'font-size': 20, 'font-weight': 800, fill: C.ink });
    T(gr, px, 56, s.parent.s, { 'text-anchor': 'middle', 'font-size': 16, fill: C.mute });
    E('path', { d: 'M' + px + ' 72 V100', stroke: C.axis, 'stroke-width': 3 }, gr);
    var G = s.group, gy = 100, rowH = 40, gh = 76 + G.items.length * rowH + 44;
    var gb = h.at(svg, 1200, { 'data-fx': 'rise', 'data-ms': 420 });
    E('rect', { x: RX + 1.5, y: gy, width: RW - 3, height: gh, rx: 10, fill: C.warnsoft, stroke: C.warn, 'stroke-width': 3, 'stroke-dasharray': '8 7' }, gb);
    T(gb, RX + 24, gy + 40, G.t, { 'font-size': 20, 'font-weight': 800, fill: C.ink });
    pill(gb, RX + RW - 24 - (h.textW(G.tag, 16, true) + 24), gy + 18, G.tag, C.warn, '#FFFFFF', 16);
    G.items.forEach(function (it, k) {
      var ry = gy + 76 + k * rowH, gi = h.at(svg, 1500 + k * 160, { 'data-fx': 'fade' });
      E('rect', { x: RX + 24, y: ry, width: RW - 48, height: rowH - 8, rx: 6, fill: '#FFFFFF' }, gi);
      var cx = RX + 46, cy = ry + (rowH - 8) / 2;
      E('circle', { cx: cx, cy: cy, r: 11, fill: C.warn }, gi);
      E('path', { d: 'M' + (cx - 5) + ' ' + (cy - 5) + ' L' + (cx + 5) + ' ' + (cy + 5) + ' M' + (cx + 5) + ' ' + (cy - 5) + ' L' + (cx - 5) + ' ' + (cy + 5), stroke: '#FFFFFF', 'stroke-width': 3, 'stroke-linecap': 'round' }, gi);
      T(gi, cx + 24, cy + 6, it.n, { 'font-size': 18, 'font-weight': 700, fill: C.ink });
      T(gi, RX + RW - 40, cy + 6, it.s, { 'text-anchor': 'end', 'font-size': 16, fill: C.mute });
    });
    T(gb, RX + 24, gy + gh - 16, G.foot, { 'font-size': 16, fill: C.sub });
    /* 아래 진한 띠: 남기는 물음 */
    if (s.next) { var gn = h.at(svg, 2400, { 'data-fx': 'rise' });
      E('rect', { x: 0, y: 452, width: 1168, height: 56, rx: 8, fill: C.dark }, gn);
      pill(gn, 18, 466, s.nextTag || '다음 물음', C.main, '#FFFFFF', 16);
      T(gn, Math.max(140, 18 + h.textW(s.nextTag || '다음 물음', 16, true) + 24 + 14), 487, s.next, { 'font-size': 20, 'font-weight': 700, fill: '#FFFFFF' }) }
  };
})();
