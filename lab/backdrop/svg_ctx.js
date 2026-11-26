class SvgCtx {
  constructor(width, height) {
    this.width = width;
    this.height = height;
    this._state = this._initialState();
    this._stack = [];
    this._body = [];
    this._defs = [];
    this._clipStack = [];
    this._path = null;
    this._clipId = 0;
    this._lastFill = null; // for merging consecutive fills
  }

  _initialState() {
    return {
      transform: [1, 0, 0, 1, 0, 0],
      fillStyle: '#000',
      strokeStyle: '#000',
      lineWidth: 1,
      lineCap: 'butt',
      lineJoin: 'miter',
      globalAlpha: 1,
      lineDash: [],
      font: '10px sans-serif',
      textAlign: 'start',
      textBaseline: 'alphabetic'
    };
  }

  // ----- matrix helpers -----
  static _mMult(m, n) {
    return [
      m[0]*n[0] + m[2]*n[1],
      m[1]*n[0] + m[3]*n[1],
      m[0]*n[2] + m[2]*n[3],
      m[1]*n[2] + m[3]*n[3],
      m[0]*n[4] + m[2]*n[5] + m[4],
      m[1]*n[4] + m[3]*n[5] + m[5]
    ];
  }
  static _mTransform(m, x, y) {
    return [m[0]*x + m[2]*y + m[4], m[1]*x + m[3]*y + m[5]];
  }
  static _mDet(m) { return m[0]*m[3] - m[1]*m[2]; }
  static _mSqrtAbsDet(m) { return Math.sqrt(Math.abs(SvgCtx._mDet(m))); }
  static _mRotateDeg(m) {
    // extract rotation in degrees from matrix (assuming no skew)
    return Math.atan2(m[1], m[0]) * 180 / Math.PI;
  }

  // ----- color parsing -----
  static _parseColor(str) {
    // returns {color: 'rgb(...)', opacity: 1} or {color: '#...', opacity: 1}
    // handles rgba, hsla, rgb, hsl, hex, named
    SvgCtx._cc = SvgCtx._cc || new Map();
    if (SvgCtx._cc.has(str)) return SvgCtx._cc.get(str);
    const r = SvgCtx._parseColor0(str);
    SvgCtx._cc.set(str, r);
    return r;
  }
  static _parseColor0(str) {
    const ctx = typeof document !== 'undefined' ? document.createElement('canvas').getContext('2d') : null;
    if (ctx) {
      ctx.fillStyle = str;
      const computed = ctx.fillStyle;
      if (computed.startsWith('rgba') || computed.startsWith('hsla')) {
        const m = computed.match(/\(([^)]+)\)/)[1].split(',');
        const alpha = parseFloat(m.pop());
        return {color: `${computed.split('(')[0]}(${m.join(',')})`, opacity: alpha};
      }
      return {color: computed, opacity: 1};
    }
    // Node fallback: simple parsing for common formats
    if (str.startsWith('rgba(') || str.startsWith('hsla(')) {
      const m = str.match(/\(([^)]+)\)/)[1].split(',');
      const alpha = parseFloat(m.pop());
      return {color: `${str.split('(')[0]}(${m.join(',')})`, opacity: alpha};
    }
    return {color: str, opacity: 1};
  }

  // ----- font parsing -----
  static _parseFont(font) {
    // returns {size: px, family: string, weight: string, style: string}
    // very simplified: expects "size family" or "weight style size family"
    const parts = font.split(' ');
    let i = 0, weight = 'normal', style = 'normal', size = 10, family = 'sans-serif';
    while (i < parts.length) {
      const p = parts[i];
      if (p.endsWith('px')) { size = parseFloat(p); i++; break; }
      if (['bold','bolder','lighter','100','200','300','400','500','600','700','800','900'].includes(p)) { weight = p; i++; continue; }
      if (['italic','oblique'].includes(p)) { style = p; i++; continue; }
      break;
    }
    family = parts.slice(i).join(' ');
    return {size, family, weight, style};
  }

  // ----- number formatting -----
  static _fmt(n) {
    const s = Number(n.toFixed(1)).toString();
    return s.endsWith('.0') ? s.slice(0, -2) : s;
  }

  // ----- path builder -----
  _beginPath() {
    this._path = {cmds: [], start: null, current: null};
  }
  _moveTo(x, y) {
    const [tx, ty] = SvgCtx._mTransform(this._state.transform, x, y);
    this._path.cmds.push(`M${SvgCtx._fmt(tx)} ${SvgCtx._fmt(ty)}`);
    this._path.start = this._path.current = [tx, ty];
  }
  _lineTo(x, y) {
    const [tx, ty] = SvgCtx._mTransform(this._state.transform, x, y);
    this._path.cmds.push(`L${SvgCtx._fmt(tx)} ${SvgCtx._fmt(ty)}`);
    this._path.current = [tx, ty];
  }
  _bezierCurveTo(cp1x, cp1y, cp2x, cp2y, x, y) {
    const [tx1, ty1] = SvgCtx._mTransform(this._state.transform, cp1x, cp1y);
    const [tx2, ty2] = SvgCtx._mTransform(this._state.transform, cp2x, cp2y);
    const [tx, ty] = SvgCtx._mTransform(this._state.transform, x, y);
    this._path.cmds.push(`C${SvgCtx._fmt(tx1)} ${SvgCtx._fmt(ty1)} ${SvgCtx._fmt(tx2)} ${SvgCtx._fmt(ty2)} ${SvgCtx._fmt(tx)} ${SvgCtx._fmt(ty)}`);
    this._path.current = [tx, ty];
  }
  _quadraticCurveTo(cpx, cpy, x, y) {
    const m = this._state.transform;
    const [qx, qy] = SvgCtx._mTransform(m, cpx, cpy);
    const [tx, ty] = SvgCtx._mTransform(m, x, y);
    if (!this._path.current) { this._moveTo(cpx, cpy); }
    this._path.cmds.push(`Q${SvgCtx._fmt(qx)} ${SvgCtx._fmt(qy)} ${SvgCtx._fmt(tx)} ${SvgCtx._fmt(ty)}`);
    this._path.current = [tx, ty];
  }
  _closePath() {
    if (this._path.current && this._path.start) {
      this._path.cmds.push('Z');
      this._path.current = this._path.start;
    }
  }
  _rect(x, y, w, h) {
    this._moveTo(x, y);
    this._lineTo(x + w, y);
    this._lineTo(x + w, y + h);
    this._lineTo(x, y + h);
    this._closePath();
  }
  _roundRect(x, y, w, h, radii) {
    // radii: number or [tl, tr, br, bl] or [tl, tr, br, bl] each can be number or [x,y]
    // simplified: assume number for all corners
    const r = typeof radii === 'number' ? radii : (Array.isArray(radii) ? radii[0] : 0);
    if (r <= 0) { this._rect(x, y, w, h); return; }
    const r2 = Math.min(r, w/2, h/2);
    this._moveTo(x + r2, y);
    this._lineTo(x + w - r2, y);
    this._arcToBezier(x + w - r2, y + r2, x + w, y + r2, r2, r2, 0, false);
    this._lineTo(x + w, y + h - r2);
    this._arcToBezier(x + w - r2, y + h - r2, x + w - r2, y + h, r2, r2, 0, false);
    this._lineTo(x + r2, y + h);
    this._arcToBezier(x + r2, y + h - r2, x, y + h - r2, r2, r2, 0, false);
    this._lineTo(x, y + r2);
    this._arcToBezier(x + r2, y + r2, x + r2, y, r2, r2, 0, false);
    this._closePath();
  }
  _arcToBezier(cx, cy, x, y, rx, ry, rot, ccw) {
    // helper for roundRect: quarter circle/ellipse from current point to (x,y) with center (cx,cy)
    // We'll use a single cubic bezier for 90 deg.
    const [sx, sy] = this._path.current;
    // angle from center to start and end
    const a0 = Math.atan2(sy - cy, sx - cx);
    const a1 = Math.atan2(y - cy, x - cx);
    let da = a1 - a0;
    if (ccw) { while (da > 0) da -= 2*Math.PI; }
    else { while (da < 0) da += 2*Math.PI; }
    // split into 90 deg segments
    const segments = Math.ceil(Math.abs(da) / (Math.PI/2));
    for (let i = 0; i < segments; i++) {
      const aStart = a0 + da * i / segments;
      const aEnd = a0 + da * (i+1) / segments;
      const cosS = Math.cos(aStart), sinS = Math.sin(aStart);
      const cosE = Math.cos(aEnd), sinE = Math.sin(aEnd);
      const k = 4/3 * Math.tan((aEnd - aStart)/4);
      const cp1x = cx + rx * (cosS - k * sinS);
      const cp1y = cy + ry * (sinS + k * cosS);
      const cp2x = cx + rx * (cosE + k * sinE);
      const cp2y = cy + ry * (sinE - k * cosE);
      const ex = cx + rx * cosE;
      const ey = cy + ry * sinE;
      this._bezierCurveTo(cp1x, cp1y, cp2x, cp2y, ex, ey);
    }
  }
  _arc(x, y, r, a0, a1, ccw) {
    this._ellipse(x, y, r, r, 0, a0, a1, ccw);
  }
  _ellipse(x, y, rx, ry, rot, a0, a1, ccw) {
    // if subpath open, lineTo start point
    const cosA0 = Math.cos(a0), sinA0 = Math.sin(a0);
    const startX = x + rx * cosA0;
    const startY = y + ry * sinA0;
    if (this._path.current) {
      const [cx, cy] = this._path.current;
      if (cx !== startX || cy !== startY) this._lineTo(startX, startY);
    } else {
      this._moveTo(startX, startY);
    }
    let da = a1 - a0;
    if (ccw) { while (da > 0) da -= 2*Math.PI; }
    else { while (da < 0) da += 2*Math.PI; }
    const segments = Math.ceil(Math.abs(da) / (Math.PI/2));
    for (let i = 0; i < segments; i++) {
      const aStart = a0 + da * i / segments;
      const aEnd = a0 + da * (i+1) / segments;
      const cosS = Math.cos(aStart), sinS = Math.sin(aStart);
      const cosE = Math.cos(aEnd), sinE = Math.sin(aEnd);
      const k = 4/3 * Math.tan((aEnd - aStart)/4);
      // control points in unrotated ellipse space
      const cp1x = x + rx * (cosS - k * sinS);
      const cp1y = y + ry * (sinS + k * cosS);
      const cp2x = x + rx * (cosE + k * sinE);
      const cp2y = y + ry * (sinE - k * cosE);
      const ex = x + rx * cosE;
      const ey = y + ry * sinE;
      // rotate control points and end point
      const rotCos = Math.cos(rot), rotSin = Math.sin(rot);
      const rotPt = (px, py) => {
        const dx = px - x, dy = py - y;
        return [x + dx*rotCos - dy*rotSin, y + dx*rotSin + dy*rotCos];
      };
      const [rcp1x, rcp1y] = rotPt(cp1x, cp1y);
      const [rcp2x, rcp2y] = rotPt(cp2x, cp2y);
      const [rex, rey] = rotPt(ex, ey);
      this._bezierCurveTo(rcp1x, rcp1y, rcp2x, rcp2y, rex, rey);
    }
  }
  _arcTo(x1, y1, x2, y2, r) {
    // simplified: not fully implemented, fallback to lineTo
    this._lineTo(x1, y1);
  }

  _pathString() {
    return this._path.cmds.join(' ');
  }
  _pathEmpty() {
    return !this._path || this._path.cmds.length === 0;
  }

  // ----- SVG emission -----
  _emitFill(fillRule) {
    if (this._pathEmpty()) return;
    const {fillStyle, globalAlpha} = this._state;
    const {color, opacity} = SvgCtx._parseColor(fillStyle);
    const finalOpacity = opacity * globalAlpha;
    if (finalOpacity <= 0) return;
    const d = this._pathString();
    const attrs = {fill: color};
    if (finalOpacity < 1) attrs['fill-opacity'] = SvgCtx._fmt(finalOpacity);
    if (fillRule === 'evenodd') attrs['fill-rule'] = 'evenodd';
    attrs.d = d;
    // clip group
    const clipAttr = '';
    const el = `<path ${Object.entries(attrs).map(([k,v])=>`${k}="${v}"`).join(' ')}/>`;
    // merge with previous fill if same attributes and same clip group
    const last = this._lastFill;
    if (last && last.clip === this._clipStack.length &&
        last.color === color && last.opacity === finalOpacity && last.rule === (fillRule||'nonzero')) {
      // merge: replace last element's d with concatenated
      const idx = this._body.length - 1;
      const oldEl = this._body[idx];
      const newD = oldEl.replace(/d="[^"]*"/, `d="${oldEl.match(/d="([^"]*)"/)[1]} ${d}"`);
      this._body[idx] = newD;
      last.d += ' ' + d;
    } else {
      this._body.push(el);
      this._lastFill = {clip: this._clipStack.length, color, opacity: finalOpacity, rule: fillRule||'nonzero', d};
    }
  }
  _emitStroke() {
    if (this._pathEmpty()) return;
    const {strokeStyle, lineWidth, lineCap, lineJoin, lineDash, globalAlpha} = this._state;
    const {color, opacity} = SvgCtx._parseColor(strokeStyle);
    const finalOpacity = opacity * globalAlpha;
    if (finalOpacity <= 0) return;
    const scale = SvgCtx._mSqrtAbsDet(this._state.transform);
    const sw = lineWidth * scale;
    const d = this._pathString();
    const attrs = {fill: 'none', stroke: color};
    if (finalOpacity < 1) attrs['stroke-opacity'] = SvgCtx._fmt(finalOpacity);
    attrs['stroke-width'] = SvgCtx._fmt(sw);
    if (lineCap !== 'round') attrs['stroke-linecap'] = lineCap;
    if (lineJoin !== 'round') attrs['stroke-linejoin'] = lineJoin;
    if (lineDash.length) attrs['stroke-dasharray'] = lineDash.map(v => SvgCtx._fmt(v * scale)).join(',');
    attrs.d = d;
    const clipAttr = '';
    const el = `<path ${Object.entries(attrs).map(([k,v])=>`${k}="${v}"`).join(' ')}/>`;
    this._body.push(el);
    this._lastFill = null; // break fill merging
  }

  // ----- public API -----
  save() {
    const copy = JSON.parse(JSON.stringify(this._state));
    copy._clipDepth = this._clipStack.length;
    this._stack.push(copy);
  }
  restore() {
    if (this._stack.length) {
      this._state = this._stack.pop();
      // close clip groups if any were opened after the save
      while (this._clipStack.length > this._state._clipDepth) {
        this._body.push('</g>');
        this._clipStack.pop();
        this._lastFill = null;
      }
    }
  }

  // transform
  setTransform(a, b, c, d, e, f) {
    if (typeof a === 'object' && a) { // DOMMatrix-like
      this._state.transform = [a.a, a.b, a.c, a.d, a.e, a.f];
    } else {
      this._state.transform = [a, b, c, d, e, f];
    }
  }
  transform(a, b, c, d, e, f) {
    this._state.transform = SvgCtx._mMult(this._state.transform, [a, b, c, d, e, f]);
  }
  translate(x, y) { this.transform(1, 0, 0, 1, x, y); }
  rotate(angle) { this.transform(Math.cos(angle), Math.sin(angle), -Math.sin(angle), Math.cos(angle), 0, 0); }
  scale(x, y) { this.transform(x, 0, 0, y, 0, 0); }
  resetTransform() { this._state.transform = [1,0,0,1,0,0]; }

  // path
  beginPath() { this._beginPath(); }
  closePath() { this._closePath(); }
  moveTo(x, y) { this._moveTo(x, y); }
  lineTo(x, y) { this._lineTo(x, y); }
  quadraticCurveTo(cpx, cpy, x, y) { this._quadraticCurveTo(cpx, cpy, x, y); }
  bezierCurveTo(cp1x, cp1y, cp2x, cp2y, x, y) { this._bezierCurveTo(cp1x, cp1y, cp2x, cp2y, x, y); }
  arc(x, y, r, a0, a1, ccw) { this._arc(x, y, r, a0, a1, ccw); }
  ellipse(x, y, rx, ry, rot, a0, a1, ccw) { this._ellipse(x, y, rx, ry, rot, a0, a1, ccw); }
  arcTo(x1, y1, x2, y2, r) { this._arcTo(x1, y1, x2, y2, r); }
  rect(x, y, w, h) { this._rect(x, y, w, h); }
  roundRect(x, y, w, h, radii) { this._roundRect(x, y, w, h, radii); }

  // painting
  fill(fillRule) { this._emitFill(fillRule); }
  stroke() { this._emitStroke(); }
  fillRect(x, y, w, h) {
    const keep = this._path;
    this.beginPath();
    this._rect(x, y, w, h);
    this._emitFill('nonzero');
    this._path = keep;
  }
  strokeRect(x, y, w, h) {
    const keep = this._path;
    this.beginPath();
    this._rect(x, y, w, h);
    this._emitStroke();
    this._path = keep;
  }
  clearRect(x, y, w, h) {
    if (x <= 0 && y <= 0 && w >= this.width && h >= this.height) {
      this._body = [];
      this._defs = [];
      this._clipStack = [];
      this._lastFill = null;
    }
  }
  fillText(text, x, y) {
    const {font, textAlign, textBaseline, globalAlpha, fillStyle} = this._state;
    const {color, opacity} = SvgCtx._parseColor(fillStyle);
    const finalOpacity = opacity * globalAlpha;
    if (finalOpacity <= 0) return;
    const {size, family, weight, style} = SvgCtx._parseFont(font);
    const scale = SvgCtx._mSqrtAbsDet(this._state.transform);
    const fs = size * scale;
    const [tx, ty] = SvgCtx._mTransform(this._state.transform, x, y);
    const rot = SvgCtx._mRotateDeg(this._state.transform);
    // text-anchor
    let anchor = 'start';
    if (textAlign === 'center') anchor = 'middle';
    else if (textAlign === 'end' || textAlign === 'right') anchor = 'end';
    // dominant-baseline
    let baseline = 'alphabetic';
    const map = {middle: 'central', top: 'hanging', bottom: 'text-after-edge', hanging: 'hanging', ideographic: 'ideographic'};
    if (map[textBaseline]) baseline = map[textBaseline];
    // escape XML
    const esc = text.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&apos;');
    let transformAttr = '';
    if (Math.abs(rot) > 0.01) {
      transformAttr = ` transform="rotate(${SvgCtx._fmt(rot)} ${SvgCtx._fmt(tx)} ${SvgCtx._fmt(ty)})"`;
    }
    const clipAttr = '';
    const el = `<text x="${SvgCtx._fmt(tx)}" y="${SvgCtx._fmt(ty)}" font-family="${family}" font-size="${SvgCtx._fmt(fs)}" font-weight="${weight}" font-style="${style}" text-anchor="${anchor}" dominant-baseline="${baseline}" fill="${color}" fill-opacity="${SvgCtx._fmt(finalOpacity)}"${clipAttr}${transformAttr}>${esc}</text>`;
    this._body.push(el);
    this._lastFill = null;
  }
  strokeText() {} // ignored

  // clip
  clip(fillRule) {
    if (this._pathEmpty()) return;
    const id = `c${++this._clipId}`;
    const d = this._pathString();
    this._defs.push(`<clipPath id="${id}"><path d="${d}" fill-rule="${fillRule||'nonzero'}"/></clipPath>`);
    this._clipStack.push(id);
    this._lastFill = null;
    this._body.push(`<g clip-path="url(#${id})">`);
  }

  // text measurement
  measureText(text) {
    const {size} = SvgCtx._parseFont(this._state.font);
    return {width: text.length * size * 0.55};
  }

  // unsupported no-ops
  createLinearGradient() { return {addColorStop(){}, _first: '#000'}; }
  createRadialGradient() { return {addColorStop(){}, _first: '#000'}; }
  drawImage() {}
  get shadowBlur() { return 0; } set shadowBlur(v) {}
  get globalCompositeOperation() { return 'source-over'; } set globalCompositeOperation(v) {}
  get imageSmoothingEnabled() { return true; } set imageSmoothingEnabled(v) {}
  get filter() { return 'none'; } set filter(v) {}
  isPointInPath() { return false; }
  isPointInStroke() { return false; }

  // properties (plain fields)
  get fillStyle() { return this._state.fillStyle; }
  set fillStyle(v) { this._state.fillStyle = v; }
  get strokeStyle() { return this._state.strokeStyle; }
  set strokeStyle(v) { this._state.strokeStyle = v; }
  get lineWidth() { return this._state.lineWidth; }
  set lineWidth(v) { this._state.lineWidth = v; }
  get lineCap() { return this._state.lineCap; }
  set lineCap(v) { this._state.lineCap = v; }
  get lineJoin() { return this._state.lineJoin; }
  set lineJoin(v) { this._state.lineJoin = v; }
  get globalAlpha() { return this._state.globalAlpha; }
  set globalAlpha(v) { this._state.globalAlpha = v; }
  get lineDash() { return this._state.lineDash; }
  set lineDash(v) { this._state.lineDash = v; }
  get font() { return this._state.font; }
  set font(v) { this._state.font = v; }
  get textAlign() { return this._state.textAlign; }
  set textAlign(v) { this._state.textAlign = v; }
  get textBaseline() { return this._state.textBaseline; }
  set textBaseline(v) { this._state.textBaseline = v; }

  // serialization
  svg() {
    // close any open clip groups
    while (this._clipStack.length) {
      this._body.push('</g>');
      this._clipStack.pop();
    }
    const defs = this._defs.length ? `<defs>${this._defs.join('')}</defs>` : '';
    const body = this._body.join('');
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${this.width} ${this.height}" preserveAspectRatio="xMidYMid slice">${defs}<g stroke="none" stroke-linecap="round" stroke-linejoin="round">${body}</g></svg>`;
  }
}

// exports
if (typeof module !== 'undefined' && module.exports) module.exports = SvgCtx;
if (typeof window !== 'undefined') window.SvgCtx = SvgCtx;

// Node test
if (typeof require !== 'undefined' && require.main === module) {
  const ctx = new SvgCtx(200, 200);
  // rotated filled ellipse
  ctx.save();
  ctx.translate(100, 100);
  ctx.rotate(Math.PI/6);
  ctx.beginPath();
  ctx.ellipse(0, 0, 50, 30, 0, 0, 2*Math.PI);
  ctx.fillStyle = 'rgba(255,0,0,0.8)';
  ctx.fill();
  ctx.restore();
  // stroked quadratic curve with lineCap round
  ctx.beginPath();
  ctx.moveTo(20, 180);
  ctx.quadraticCurveTo(100, 20, 180, 180);
  ctx.strokeStyle = 'blue';
  ctx.lineWidth = 5;
  ctx.lineCap = 'round';
  ctx.stroke();
  // clipped rectangle
  ctx.save();
  ctx.beginPath();
  ctx.rect(50, 50, 100, 100);
  ctx.clip();
  ctx.fillStyle = 'green';
  ctx.fillRect(0, 0, 200, 200); // only shows inside clip
  ctx.restore();
  // rotated label
  ctx.save();
  ctx.translate(100, 50);
  ctx.rotate(-Math.PI/4);
  ctx.font = 'bold 16px Arial';
  ctx.fillStyle = 'black';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('Rotated', 0, 0);
  ctx.restore();
  console.log(ctx.svg());
}
