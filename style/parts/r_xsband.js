/* xsband(정식 부품) — S 자 띠 흐름. 굵고 연한 띠가 위 줄 왼→오, 오른쪽 반원, 아래 줄 오→왼으로 이어지고 끝은 큰 화살.
   띠 위 단계 원(주체 색), 위 줄 이름표는 띠 위, 아래 줄은 띠 아래. 띠 사이 빈 곳에 시사점 한 칸.
   steps[{who, tone:'us|cn|both', title, text, value}]  단계 4~6(앞 절반 = 위 줄, 나머지 = 아래 줄). tone = 주체 색(us 초록, cn 비교색, both 회색)
   endText  끝 화살 옆 글   impl[2줄]  시사점 */
(function () {
  var h = ECOM.h, C = ECOM.C, E = h.E, T = h.T;
  ECOM.parts.xsband = function (bd, s, ctx) {
    var svg = ctx.svg(512), st = (s.steps || []).slice(0, 6), n = st.length, top = Math.ceil(n / 2);
    var Y1 = 156, Y2 = 362, R = (Y2 - Y1) / 2, BW = 46, X0 = 40, XR = 1002, XE = 96;
    var xs1 = [], xs2 = [];
    for (var i = 0; i < top; i++) xs1.push(170 + i * 330);
    for (var j = 0; j < n - top; j++) xs2.push(830 - j * 330);
    var TONE = { us: C.main, cn: C.cmp, both: C.g65 };
    /* 띠 */
    var band = 'M' + X0 + ' ' + Y1 + ' H' + XR + ' A' + R + ' ' + R + ' 0 0 1 ' + XR + ' ' + Y2 + ' H' + XE;
    E('path', { d: band, fill: 'none', stroke: C.g18, 'stroke-width': BW, 'data-at': 0, 'data-fx': 'draw', 'data-ms': 1400 }, svg);
    E('path', { d: 'M' + (XE + 2) + ' ' + (Y2 - 40) + ' L' + (XE - 52) + ' ' + Y2 + ' L' + (XE + 2) + ' ' + (Y2 + 40) + ' Z', fill: C.g18, 'data-at': 1300, 'data-fx': 'fade' }, svg);
    /* 띠 안 방향 표시 */
    var gch = h.at(svg, 1200, { 'data-fx': 'fade', 'data-ms': 400 });
    function chev(x, y, dir) { E('path', { d: 'M' + (x - 5 * dir) + ' ' + (y - 8) + ' L' + (x + 5 * dir) + ' ' + y + ' L' + (x - 5 * dir) + ' ' + (y + 8), fill: 'none', stroke: '#FFFFFF', 'stroke-width': 3, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, gch) }
    [335, 665, 940].forEach(function (x) { chev(x, Y1, 1) });
    [995, 665, 335].forEach(function (x) { chev(x, Y2, -1) });
    /* 단계 원과 이름표 */
    function node(k, x, y, up) {
      var d = st[k], col = TONE[d.tone] || C.main, g = h.at(svg, 400 + k * 260, { 'data-fx': 'pop', 'data-ms': 320 });
      E('circle', { cx: x, cy: y, r: 25, fill: col, stroke: '#FFFFFF', 'stroke-width': 3 }, g);
      T(g, x, y + 7, String(k + 1), { 'text-anchor': 'middle', 'font-size': 20, 'font-weight': 800, fill: '#FFFFFF' });
      var gl = h.at(svg, 520 + k * 260, { 'data-fx': 'fade', 'data-ms': 320 });
      var b = up ? Y1 - BW / 2 - 18 : Y2 + BW / 2 + 30;   /* 위 줄 = 띠 위로 쌓음, 아래 줄 = 띠 아래로 */
      var lines = [];
      lines.push(['who', d.who]); lines.push(['title', d.title]); lines.push(['text', d.text]);
      var yy = up ? b - 84 : b;
      T(gl, x, yy, d.who, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: col });
      T(gl, x, yy + 27, d.title, { 'text-anchor': 'middle', 'font-size': 20, 'font-weight': 800, fill: C.ink });
      T(gl, x, yy + 53, d.text, { 'text-anchor': 'middle', 'font-size': 16, fill: C.sub });
      if (d.value) {
        var vw = h.textW(d.value, 16, true) + 22, vy = yy + 64;
        E('rect', { x: x - vw / 2, y: vy, width: vw, height: 26, rx: 13, fill: C.g08 }, gl);
        T(gl, x, vy + 19, d.value, { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.dark });
      }
    }
    xs1.forEach(function (x, k) { node(k, x, Y1, true) });
    xs2.forEach(function (x, k) { node(top + k, x, Y2, false) });
    /* 끝 화살 옆 글 */
    if (s.endText) { var ge = h.at(svg, 2100, { 'data-fx': 'fade' });
      T(ge, 22, Y2 - 52, s.endText, { 'font-size': 16, 'font-weight': 700, fill: C.dark }) }
    /* 띠 사이 시사점 */
    if (s.impl) {
      var gi = h.at(svg, 2300, { 'data-fx': 'rise', 'data-ms': 360 }), ix = 250, iy = Y1 + BW / 2 + 34;
      E('rect', { x: ix, y: iy, width: 64, height: 28, rx: 6, fill: C.g18 }, gi);
      T(gi, ix + 32, iy + 20, '시사점', { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: C.dark });
      s.impl.forEach(function (t, k) { T(gi, ix + 80, iy + 20 + k * 30, t, { 'font-size': 18, 'font-weight': 700, fill: C.ink }) });
    }
  };
})();
