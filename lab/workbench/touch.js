// the product now clamps the tip beside the pointer; docking it at the foot of the box is the lab's
const WB_SHOWTIP = showTip;
showTip = function (g, px, py) {
  WB_SHOWTIP(g, px, py);
  if (!g || WB.state.tipDock !== 'bottom' || !COARSE) return;
  const r = cv.getBoundingClientRect();
  tip.style.left = (r.left + 12) + 'px';
  tip.style.top = (r.bottom - tip.offsetHeight - 12) + 'px';
};
