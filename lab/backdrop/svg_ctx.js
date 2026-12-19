// 2026-12-06: since 1.0.0 the page builds an organ's contour as a Path2D and paints it with fill(path), stroke(path)
// and clip(path); a native Path2D cannot be read back, so capture.py swaps this recorder in while it records
class SvgPath {
  constructor() { this.calls = []; }
}
for (const name of ['moveTo', 'lineTo', 'quadraticCurveTo', 'bezierCurveTo', 'closePath', 'arc', 'ellipse', 'rect', 'roundRect'])
  SvgPath.prototype[name] = function (...args) { this.calls.push([name, args]); };

class SvgCtx {
  constructor(width, height) {
    this.width = width;
    this.height = height;
    this._state = this._initialState();
    this._stack = [];
    this._items = [];
    this._clips = {};
    this._clipStack = [];
    this._path = null;
    this._clipId = 0;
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
  static _mInvert(m) {
    const det = m[0]*m[3] - m[1]*m[2];
    return [m[3]/det, -m[1]/det, -m[2]/det, m[0]/det,
            (m[2]*m[5] - m[3]*m[4])/det, (m[1]*m[4] - m[0]*m[5])/det];
  }
  static _linearIdentity(m) {
    return Math.abs(m[0] - 1) < 1e-9 && Math.abs(m[1]) < 1e-9 && Math.abs(m[2]) < 1e-9 && Math.abs(m[3] - 1) < 1e-9;
  }

  static _parseColor(str) {
    SvgCtx._cc = SvgCtx._cc || new Map();
    if (SvgCtx._cc.has(str)) return SvgCtx._cc.get(str);
    const r = SvgCtx._parseColor0(str);
    SvgCtx._cc.set(str, r);
    return r;
  }
  static _parseColor0(str) {
    const ctx = typeof document !== 'undefined' ? document.createElement('canvas').getContext('2d') : null;
    const s = ctx ? (ctx.fillStyle = str, ctx.fillStyle) : SvgCtx._canvasColor(str);
    if (s.startsWith('rgba') || s.startsWith('hsla')) {
      const m = s.match(/\(([^)]+)\)/)[1].split(',');
      const alpha = parseFloat(m.pop());
      return {color: `${s.split('(')[0].replace('a', '')}(${m.map(v => v.trim()).join(',')})`, opacity: alpha};
    }
    return {color: s, opacity: 1};
  }

  // 2026-11-27, Chromium 145: the canvas keeps alpha in 8 bits and writes it in two decimals when they
  // read back to the same byte, else three
  static _canvasColor(str) {
    const t = String(str).trim().toLowerCase();
    let r, g, b, a = 1, m;
    if ((m = /^#([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})$/.exec(t))) {
      let h = m[1];
      if (h.length <= 4) h = h.split('').map(c => c + c).join('');
      [r, g, b] = [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16));
      if (h.length === 8) a = parseInt(h.slice(6, 8), 16) / 255;
    } else if ((m = /^rgba?\(\s*([^)]*?)\s*\)$/.exec(t))) {
      const parts = m[1].includes(',') ? m[1].split(/\s*,\s*/) : m[1].split(/\s*\/\s*|\s+/);
      if (parts.length < 3 || parts.length > 4) return str;
      const num = (v, scale) => {
        if (!/^[+-]?(\d+\.?\d*|\.\d+)(e[+-]?\d+)?%?$/.test(v)) return NaN;
        return v.endsWith('%') ? parseFloat(v) / 100 * scale : parseFloat(v);
      };
      [r, g, b] = parts.slice(0, 3).map(v => num(v, 255));
      if (parts.length === 4) a = num(parts[3], 1);
      if ([r, g, b, a].some(v => Number.isNaN(v))) return str;
      [r, g, b] = [r, g, b].map(v => Math.round(Math.min(255, Math.max(0, v))));
    } else if (t === 'transparent') {
      [r, g, b, a] = [0, 0, 0, 0];
    } else {
      return str;
    }
    const a8 = Math.round(Math.min(1, Math.max(0, a)) * 255);
    if (a8 === 255) return '#' + [r, g, b].map(v => v.toString(16).padStart(2, '0')).join('');
    const f = a8 / 255, two = Math.round(f * 100) / 100;
    const shown = Math.round(two * 255) === a8 ? two : Math.round(f * 1000) / 1000;
    return `rgba(${r}, ${g}, ${b}, ${shown})`;
  }

  static _parseFont(font) {
    const parts = font.split(' ');
    let i = 0, weight = 'normal', style = 'normal', size = 10;
    while (i < parts.length) {
      const p = parts[i];
      if (p.endsWith('px')) { size = parseFloat(p); i++; break; }
      if (['bold','bolder','lighter','100','200','300','400','500','600','700','800','900'].includes(p)) { weight = p; i++; continue; }
      if (['italic','oblique'].includes(p)) { style = p; i++; continue; }
      break;
    }
    return {size, family: parts.slice(i).join(' '), weight, style};
  }

  static _num(n, dec) {
    const s = Number(n.toFixed(dec)).toString();
    return s === '-0' ? '0' : s;
  }
  static _fmt(n) { return SvgCtx._num(n, 1); }
  static _op(n) { return SvgCtx._num(n, 3); }
  // 2026-11-27: a stroke under a rotation rasterises heavier than the same stroke baked into device
  // coordinates (an 8px line of width 1: 2198 against 1700 alpha), so a rotated draw keeps its transform
  static _matrix(m) {
    if (SvgCtx._linearIdentity(m)) return null;
    const n = SvgCtx._num;
    if (Math.abs(m[0] - m[3]) < 1e-9 && Math.abs(m[1] + m[2]) < 1e-9 && Math.abs(m[0]*m[0] + m[1]*m[1] - 1) < 1e-9) {
      const move = Math.abs(m[4]) < 5e-3 && Math.abs(m[5]) < 5e-3 ? '' : `translate(${n(m[4], 2)} ${n(m[5], 2)})`;
      return move + `rotate(${n(Math.atan2(m[1], m[0]) * 180 / Math.PI, 2)})`;
    }
    return 'matrix(' + m.slice(0, 4).map(v => n(v, 5)).concat(m.slice(4).map(v => n(v, 2))).join(' ') + ')';
  }

  // the path is kept in device space; it is written out in the space of the transform current when it is painted
  _beginPath() { this._path = {cmds: [], start: null, current: null}; }
  _dev(x, y) { return SvgCtx._mTransform(this._state.transform, x, y); }
  _moveTo(x, y) {
    const p = this._dev(x, y);
    this._path.cmds.push(['M', p]);
    this._path.start = this._path.current = p;
  }
  _lineTo(x, y) {
    if (!this._path.current) return this._moveTo(x, y);
    const p = this._dev(x, y);
    this._path.cmds.push(['L', p]);
    this._path.current = p;
  }
  _bezierCurveTo(cp1x, cp1y, cp2x, cp2y, x, y) {
    if (!this._path.current) this._moveTo(cp1x, cp1y);
    const p = this._dev(x, y);
    this._path.cmds.push(['C', this._dev(cp1x, cp1y), this._dev(cp2x, cp2y), p]);
    this._path.current = p;
  }
  _quadraticCurveTo(cpx, cpy, x, y) {
    if (!this._path.current) this._moveTo(cpx, cpy);
    const p = this._dev(x, y);
    this._path.cmds.push(['Q', this._dev(cpx, cpy), p]);
    this._path.current = p;
  }
  _closePath() {
    if (this._path.current && this._path.start) {
      this._path.cmds.push(['Z']);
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
    const r = typeof radii === 'number' ? radii : (Array.isArray(radii) ? radii[0] : 0);
    if (r <= 0) { this._rect(x, y, w, h); return; }
    const r2 = Math.min(r, w/2, h/2);
    this._moveTo(x + r2, y);
    this._lineTo(x + w - r2, y);
    this._ellipse(x + w - r2, y + r2, r2, r2, 0, -Math.PI/2, 0, false);
    this._lineTo(x + w, y + h - r2);
    this._ellipse(x + w - r2, y + h - r2, r2, r2, 0, 0, Math.PI/2, false);
    this._lineTo(x + r2, y + h);
    this._ellipse(x + r2, y + h - r2, r2, r2, 0, Math.PI/2, Math.PI, false);
    this._lineTo(x, y + r2);
    this._ellipse(x + r2, y + r2, r2, r2, 0, Math.PI, 3*Math.PI/2, false);
    this._closePath();
  }
  _ellipse(x, y, rx, ry, rot, a0, a1, ccw) {
    const rc = Math.cos(rot), rs = Math.sin(rot);
    const at = (cx, cy) => { const dx = cx - x, dy = cy - y; return [x + dx*rc - dy*rs, y + dx*rs + dy*rc]; };
    const [sx, sy] = at(x + rx * Math.cos(a0), y + ry * Math.sin(a0));
    const cur = this._path.current, dev = this._dev(sx, sy);
    if (!cur) this._moveTo(sx, sy);
    else if (Math.abs(cur[0] - dev[0]) > 1e-6 || Math.abs(cur[1] - dev[1]) > 1e-6) this._lineTo(sx, sy);
    let da = a1 - a0;
    if (!ccw && da >= 2*Math.PI) da = 2*Math.PI;
    else if (ccw && da <= -2*Math.PI) da = -2*Math.PI;
    else if (ccw) { while (da > 0) da -= 2*Math.PI; }
    else { while (da < 0) da += 2*Math.PI; }
    const segments = Math.max(1, Math.ceil(Math.abs(da) / (Math.PI/2) - 1e-9));
    for (let i = 0; i < segments; i++) {
      const aS = a0 + da * i / segments, aE = a0 + da * (i+1) / segments;
      const cS = Math.cos(aS), sS = Math.sin(aS), cE = Math.cos(aE), sE = Math.sin(aE);
      const k = 4/3 * Math.tan((aE - aS)/4);
      const [p1x, p1y] = at(x + rx * (cS - k * sS), y + ry * (sS + k * cS));
      const [p2x, p2y] = at(x + rx * (cE + k * sE), y + ry * (sE - k * cE));
      const [ex, ey] = at(x + rx * cE, y + ry * sE);
      this._bezierCurveTo(p1x, p1y, p2x, p2y, ex, ey);
    }
  }

  _pathEmpty() { return !this._path || this._path.cmds.length === 0; }
  _pathString(m) {
    const inv = m ? SvgCtx._mInvert(this._state.transform) : null, f = SvgCtx._fmt;
    const pt = p => { const q = inv ? SvgCtx._mTransform(inv, p[0], p[1]) : p; return f(q[0]) + ' ' + f(q[1]); };
    return this._path.cmds.map(c => c[0] + c.slice(1).map(pt).join(' ')).join(' ');
  }
  _put(tag, attrs, extra) {
    const t = SvgCtx._matrix(this._state.transform);
    this._items.push(Object.assign({tag, a: attrs, t, clip: this._clipStack.slice()}, extra));
    return t;
  }

  _emitFill(fillRule) {
    if (this._pathEmpty()) return;
    const {color, opacity} = SvgCtx._parseColor(this._state.fillStyle);
    const op = opacity * this._state.globalAlpha;
    if (op <= 0) return;
    const attrs = {fill: color};
    if (op < 1) attrs['fill-opacity'] = SvgCtx._op(op);
    if (fillRule === 'evenodd') attrs['fill-rule'] = 'evenodd';
    const t = this._put('path', attrs, {});
    this._items[this._items.length - 1].d = this._pathString(t);
  }
  _emitStroke() {
    if (this._pathEmpty()) return;
    const {strokeStyle, lineWidth, lineCap, lineJoin, lineDash, globalAlpha} = this._state;
    const {color, opacity} = SvgCtx._parseColor(strokeStyle);
    const op = opacity * globalAlpha;
    if (op <= 0) return;
    const attrs = {fill: 'none', stroke: color};
    if (op < 1) attrs['stroke-opacity'] = SvgCtx._op(op);
    attrs['stroke-width'] = SvgCtx._num(lineWidth, 2);
    if (lineCap !== 'round') attrs['stroke-linecap'] = lineCap;
    if (lineJoin !== 'round') attrs['stroke-linejoin'] = lineJoin;
    if (lineDash.length) attrs['stroke-dasharray'] = lineDash.map(v => SvgCtx._num(v, 2)).join(',');
    const t = this._put('path', attrs, {});
    this._items[this._items.length - 1].d = this._pathString(t);
  }

  save() {
    const copy = JSON.parse(JSON.stringify(this._state));
    copy._clipDepth = this._clipStack.length;
    this._stack.push(copy);
  }
  restore() {
    if (this._stack.length) {
      this._state = this._stack.pop();
      this._clipStack.length = Math.min(this._clipStack.length, this._state._clipDepth);
    }
  }

  setTransform(a, b, c, d, e, f) {
    if (typeof a === 'object' && a) this._state.transform = [a.a, a.b, a.c, a.d, a.e, a.f];
    else this._state.transform = [a, b, c, d, e, f];
  }
  getTransform() { const m = this._state.transform; return new DOMMatrix(m); }
  transform(a, b, c, d, e, f) { this._state.transform = SvgCtx._mMult(this._state.transform, [a, b, c, d, e, f]); }
  translate(x, y) { this.transform(1, 0, 0, 1, x, y); }
  rotate(angle) { this.transform(Math.cos(angle), Math.sin(angle), -Math.sin(angle), Math.cos(angle), 0, 0); }
  scale(x, y) { this.transform(x, 0, 0, y, 0, 0); }
  resetTransform() { this._state.transform = [1,0,0,1,0,0]; }

  beginPath() { this._beginPath(); }
  closePath() { this._closePath(); }
  moveTo(x, y) { this._moveTo(x, y); }
  lineTo(x, y) { this._lineTo(x, y); }
  quadraticCurveTo(cpx, cpy, x, y) { this._quadraticCurveTo(cpx, cpy, x, y); }
  bezierCurveTo(cp1x, cp1y, cp2x, cp2y, x, y) { this._bezierCurveTo(cp1x, cp1y, cp2x, cp2y, x, y); }
  arc(x, y, r, a0, a1, ccw) { this._ellipse(x, y, r, r, 0, a0, a1, ccw); }
  ellipse(x, y, rx, ry, rot, a0, a1, ccw) { this._ellipse(x, y, rx, ry, rot, a0, a1, ccw); }
  arcTo(x1, y1, x2, y2, r) { this._lineTo(x1, y1); }
  rect(x, y, w, h) { this._rect(x, y, w, h); }
  roundRect(x, y, w, h, radii) { this._roundRect(x, y, w, h, radii); }

  _with(path, paint) {
    const keep = this._path;
    this.beginPath();
    for (const [name, args] of path.calls) this[name](...args);
    paint();
    this._path = keep;
  }
  fill(a, b) { if (a instanceof SvgPath) this._with(a, () => this._emitFill(b)); else this._emitFill(a); }
  stroke(a) { if (a instanceof SvgPath) this._with(a, () => this._emitStroke()); else this._emitStroke(); }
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
      this._items = [];
      this._clips = {};
      this._clipStack = [];
    }
  }
  fillText(text, x, y) {
    const {font, textAlign, textBaseline, globalAlpha, fillStyle} = this._state;
    const {color, opacity} = SvgCtx._parseColor(fillStyle);
    const op = opacity * globalAlpha;
    if (op <= 0) return;
    const {size, family, weight, style} = SvgCtx._parseFont(font);
    const anchor = textAlign === 'center' ? 'middle' : (textAlign === 'end' || textAlign === 'right') ? 'end' : 'start';
    const baseline = {middle: 'central', top: 'hanging', bottom: 'text-after-edge', hanging: 'hanging', ideographic: 'ideographic'}[textBaseline] || 'alphabetic';
    const attrs = {'font-family': family, 'font-size': SvgCtx._num(size, 2) + 'px', 'font-weight': weight, 'font-style': style,
                   'text-anchor': anchor, 'dominant-baseline': baseline, fill: color};
    if (op < 1) attrs['fill-opacity'] = SvgCtx._op(op);
    const t = this._put('text', attrs, {text});
    const [px, py] = t ? [x, y] : this._dev(x, y);
    Object.assign(this._items[this._items.length - 1], {x: SvgCtx._fmt(px), y: SvgCtx._fmt(py)});
  }
  strokeText() {}

  clip(a, b) {
    if (a instanceof SvgPath) return this._with(a, () => this.clip(b));
    const fillRule = a;
    if (this._pathEmpty()) return;
    const id = `c-${++this._clipId}`, t = SvgCtx._matrix(this._state.transform);
    this._clips[id] = {d: this._pathString(t), t, rule: fillRule === 'evenodd' ? 'evenodd' : 'nonzero'};
    this._clipStack.push(id);
  }

  measureText(text) {
    const {size} = SvgCtx._parseFont(this._state.font);
    return {width: text.length * size * 0.55};
  }

  // a gradient is flattened: a linear one to the stop nearest its middle, a radial one to its centre stop at a third of its strength
  createLinearGradient() { return {stops: [], addColorStop(o, c) { this.stops.push([o, c]); },
    flat() { return this.stops.slice().sort((p, q) => Math.abs(p[0] - 0.5) - Math.abs(q[0] - 0.5))[0]?.[1] || '#000'; }}; }
  createRadialGradient() { return {stops: [], addColorStop(o, c) { this.stops.push([o, c]); },
    flat() { const c = SvgCtx._parseColor(this.stops[0]?.[1] || '#000'); return c.color.replace('rgb(', 'rgba(').replace(')', ',' + SvgCtx._op(c.opacity / 3) + ')'); }}; }
  drawImage() {}
  setLineDash(v) { this._state.lineDash = Array.from(v || []); }
  getLineDash() { return this._state.lineDash.slice(); }
  get shadowBlur() { return 0; } set shadowBlur(v) {}
  get globalCompositeOperation() { return 'source-over'; } set globalCompositeOperation(v) {}
  get imageSmoothingEnabled() { return true; } set imageSmoothingEnabled(v) {}
  get filter() { return 'none'; } set filter(v) {}
  isPointInPath() { return false; }
  isPointInStroke() { return false; }

  get fillStyle() { return this._state.fillStyle; }
  set fillStyle(v) { this._state.fillStyle = v && v.flat ? v.flat() : v; }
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
  get font() { return this._state.font; }
  set font(v) { this._state.font = v; }
  get textAlign() { return this._state.textAlign; }
  set textAlign(v) { this._state.textAlign = v; }
  get textBaseline() { return this._state.textBaseline; }
  set textBaseline(v) { this._state.textBaseline = v; }

  // the draw list in paint order: capture.py packs it, svg() writes it out plainly
  list() { return {width: this.width, height: this.height, items: this._items, clips: this._clips}; }

  svg() {
    const q = v => String(v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
    const at = a => Object.entries(a).map(([k, v]) => ` ${k}="${q(v)}"`).join('');
    const defs = Object.entries(this._clips).map(([id, c]) =>
      `<clipPath id="${id}"><path${c.t ? ` transform="${c.t}"` : ''} clip-rule="${c.rule}" d="${c.d}"/></clipPath>`).join('');
    let open = [], body = '';
    for (const it of this._items) {
      let n = 0;
      while (n < open.length && n < it.clip.length && open[n] === it.clip[n]) n++;
      while (open.length > n) { body += '</g>'; open.pop(); }
      for (const id of it.clip.slice(n)) { body += `<g clip-path="url(#${id})">`; open.push(id); }
      const t = it.t ? ` transform="${it.t}"` : '';
      body += it.tag === 'text'
        ? `<text${t} x="${it.x}" y="${it.y}"${at(it.a)}>${q(it.text)}</text>`
        : `<path${t}${at(it.a)} d="${it.d}"/>`;
    }
    body += '</g>'.repeat(open.length);
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${this.width} ${this.height}" preserveAspectRatio="xMidYMid slice">${defs ? `<defs>${defs}</defs>` : ''}<g stroke="none" stroke-linecap="round" stroke-linejoin="round">${body}</g></svg>`;
  }
}

if (typeof module !== 'undefined' && module.exports) { module.exports = SvgCtx; module.exports.SvgPath = SvgPath; }
if (typeof window !== 'undefined') { window.SvgCtx = SvgCtx; window.SvgPath = SvgPath; }
