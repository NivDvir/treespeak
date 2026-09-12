WB.touch = {tapped: 0};
const WB_SHOWTIP = showTip;
// hitTest's reach is 6 css px, which is a mouse cursor's precision, not a fingertip's
hitTest = function (mx, my) {
  const lx = (mx - VIEW.x) / VIEW.s, ly = (my - VIEW.y) / VIEW.s;
  let best = null, bd = 6 + (WB.touch.reaching ? WB.state.touchSlop / VIEW.s : 0), bt = 1;
  for (const g of HITS) {
    const d = g.t === 'l' ? leafHitD(lx, ly, g) : segd(lx, ly, g) - g.w / 2, t = g.t === 'l' && d < 0 ? 0 : 1;
    if (t < bt || (t === bt && d < bd)) { bt = t; bd = d; best = g; }
  }
  return best;
};
showTip = function (g, px, py) {
  WB_SHOWTIP(g, px, py);
  if (!g || WB.state.tipDock !== 'bottom' || !WB.touch.tapped) return;
  const r = cv.getBoundingClientRect();
  tip.style.width = (r.width - 24) + 'px';
  tip.style.left = (r.left + 12) + 'px';
  tip.style.top = (r.bottom - tip.offsetHeight - 12) + 'px';
};
const WB_HOVER = hover;
// a lifted finger fires pointerleave, whose hover(null) wiped the tap's own result; on touch there is
// no leaving the element, so only a tap on empty ground clears (2026-09-12)
hover = function (g, px, py) {
  if (g === null && !WB.touch.own && WB.state.tap && WB.touch.coarse) return;
  WB_HOVER(g, px, py);
};
cv.addEventListener('pointerdown', e => { WB.touch.coarse = e.pointerType !== 'mouse';
  WB.touch.from = [e.clientX, e.clientY]; }, true);
const same = (a, b) => !!a && !!b && (a.t === 'l' ? b.t === 'l' && a.f.p === b.f.p : a.p === b.p);
cv.addEventListener('pointerup', function (e) {
  if (e.pointerType === 'mouse' || !WB.state.tap || pts.size) return;
  // wasDrag calls anything over 4px a drag, which is a mouse's steadiness; a pressed fingertip
  // rolls further than that on a tap the person meant as a tap (2026-09-12)
  const f = WB.touch.from;
  if (f && Math.hypot(e.clientX - f[0], e.clientY - f[1]) > WB.state.tapDrift) return;
  const r = cv.getBoundingClientRect();
  WB.touch.reaching = 1;
  const g = hitTest(e.clientX - r.left, e.clientY - r.top);
  WB.touch.reaching = 0;
  WB.touch.tapped = 1;
  WB.touch.own = 1;
  if (g && g.t !== 'l' && same(g, HOVER)) setFocus(g.p);
  else hover(g, e.clientX, e.clientY);
  WB.touch.own = 0;
  // the product's click handler opens with `if (wasDrag) { wasDrag = false; return; }`, so this
  // consumes the tap's click and one tap reveals instead of focusing straight away (2026-09-12)
  wasDrag = true;
});
