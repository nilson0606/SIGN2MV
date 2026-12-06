// A colour box that opens a small picker under it: common colours, a hue strip, a light strip and the code.
// [2026-12-07] Replaces <input type="color">: the browser's picker keeps white white while its hue strip is
// dragged (white has no saturation), so the white subtitle colour could not be changed that way. Here the
// hue strip always gives a colour of that hue: white, black and greys become the full colour first.
import { el } from './ui.js';
import { t } from './i18n.js';

export const PALETTE = ['#FFFFFF', '#D1D5DB', '#94A3B8', '#FFF3A3', '#FFD400', '#FFA040', '#FF5A5A', '#FF7EB6',
  '#E879F9', '#A78BFA', '#7CC8FF', '#3DD9F5', '#5EEAD4', '#8CE99A', '#4ADE80', '#000000'];

export const isHex = (v) => typeof v === 'string' && /^#[0-9a-fA-F]{6}$/.test(v);

// "#RRGGBB" -> [hue 0..360, saturation 0..1, lightness 0..1]
export function hexToHsl(hex) {
  const [r, g, b] = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2;
  if (mx === mn) return [0, 0, l];
  const d = mx - mn;
  const s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn);
  const h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return [h * 60, s, l];
}

export function hslToHex(h, s, l) {
  const a = s * Math.min(l, 1 - l);
  const f = (n) => {
    const k = (n + h / 30) % 12;
    return Math.round((l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1))) * 255).toString(16).padStart(2, '0');
  };
  return `#${f(0)}${f(8)}${f(4)}`.toUpperCase();
}

// the hue strip: the colour of that hue; one with little colour (white, grey, black) becomes a full one
export function withHue(hex, hue) {
  let [, s, l] = hexToHsl(hex);
  if (s < 0.5) s = 1;
  if (l > 0.85 || l < 0.15) l = 0.6;
  return hslToHex(hue, s, l);
}

// the light strip: the same colour, darker (0) to lighter (1)
export function withLight(hex, light) {
  const [h, s] = hexToHsl(hex);
  return hslToHex(h, s, light);
}

let openPicker = null;   // one picker open at a time

// opts: {label, value, onChange(hex)}. Returns {swatch, panel, value, disabled}; put the swatch where the
// box goes and the panel under it (it is hidden until the box is clicked).
export function colorPicker({ label, value, onChange } = {}) {
  let cur = isHex(value) ? value.toUpperCase() : '#FFFFFF';
  const swatch = el('button', { type: 'button', class: 'cpk-swatch', title: label, 'aria-label': label, 'aria-expanded': 'false' });
  const dots = PALETTE.map((c) => {
    const b = el('button', { type: 'button', class: 'cpk-dot', title: c, 'aria-label': c });
    b.style.background = c;
    b.addEventListener('click', () => set(c));
    return b;
  });
  const hueKnob = el('div', { class: 'cpk-knob' });
  const hueBar = el('div', { class: 'cpk-bar cpk-hue', tabindex: '0', role: 'slider', 'aria-label': t('cpk.hue') }, hueKnob);
  const lightKnob = el('div', { class: 'cpk-knob' });
  const lightBar = el('div', { class: 'cpk-bar', tabindex: '0', role: 'slider', 'aria-label': t('cpk.light') }, lightKnob);
  const hex = el('input', { type: 'text', class: 'cpk-hex', maxlength: '7', spellcheck: 'false' });
  const bad = el('span', { class: 'small', style: 'color:var(--bad)' });
  const panel = el('div', { class: 'cpk-panel hidden', role: 'dialog', 'aria-label': label },
    el('div', { class: 'cpk-dots' }, dots),
    el('div', { class: 'muted small' }, t('cpk.hue')), hueBar,
    el('div', { class: 'muted small' }, t('cpk.light')), lightBar,
    el('div', { class: 'row', style: 'align-items:center;gap:8px' }, el('span', { class: 'muted small' }, t('cpk.hex')), hex, bad));

  function paint() {
    const [h, s, l] = hexToHsl(cur);
    swatch.style.background = cur;
    hueKnob.style.left = `${(h / 360) * 100}%`;
    lightKnob.style.left = `${l * 100}%`;
    lightBar.style.background = `linear-gradient(90deg, #000, ${hslToHex(h, s, 0.5)}, #fff)`;
    hueBar.setAttribute('aria-valuenow', String(Math.round(h)));
    lightBar.setAttribute('aria-valuenow', String(Math.round(l * 100)));
    if (document.activeElement !== hex) hex.value = cur;
  }
  function set(v) {
    cur = v.toUpperCase();
    bad.textContent = '';
    paint();
    if (onChange) onChange(cur);
  }

  function strip(bar, fn, step) {
    const at = (e) => {
      const r = bar.getBoundingClientRect();
      set(fn(Math.min(1, Math.max(0, (e.clientX - r.left) / r.width))));
    };
    bar.addEventListener('pointerdown', (e) => {
      bar.setPointerCapture(e.pointerId);
      at(e);
      bar.onpointermove = at;
    });
    const stop = () => { bar.onpointermove = null; };
    bar.addEventListener('pointerup', stop);
    bar.addEventListener('pointercancel', stop);
    bar.addEventListener('keydown', (e) => {   // arrow keys: 2 % a press
      const d = { ArrowLeft: -0.02, ArrowDown: -0.02, ArrowRight: 0.02, ArrowUp: 0.02 }[e.key];
      if (!d) return;
      e.preventDefault();
      set(fn(Math.min(1, Math.max(0, step() + d))));
    });
  }
  strip(hueBar, (p) => withHue(cur, p * 359.9), () => hexToHsl(cur)[0] / 360);
  strip(lightBar, (p) => withLight(cur, p), () => hexToHsl(cur)[2]);

  hex.addEventListener('input', () => {
    let v = hex.value.trim();
    if (v && !v.startsWith('#')) v = `#${v}`;
    if (isHex(v)) set(v);
    else bad.textContent = t('cpk.hex_bad');
  });
  hex.addEventListener('blur', () => { hex.value = cur; bad.textContent = ''; });

  function outside(e) {
    if (!panel.isConnected) { close(); return; }
    if (!panel.contains(e.target) && !swatch.contains(e.target)) close();
  }
  function onKey(e) { if (e.key === 'Escape') close(); }
  function close() {
    panel.classList.add('hidden');
    swatch.setAttribute('aria-expanded', 'false');
    document.removeEventListener('pointerdown', outside, true);
    document.removeEventListener('keydown', onKey);
    if (openPicker === close) openPicker = null;
  }
  function open() {
    if (openPicker) openPicker();
    panel.classList.remove('hidden');
    swatch.setAttribute('aria-expanded', 'true');
    document.addEventListener('pointerdown', outside, true);
    document.addEventListener('keydown', onKey);
    openPicker = close;
  }
  swatch.addEventListener('click', () => (panel.classList.contains('hidden') ? open() : close()));

  paint();
  return {
    swatch, panel,
    get value() { return cur; },
    set value(v) { if (isHex(v)) { cur = v.toUpperCase(); bad.textContent = ''; paint(); } },
    get disabled() { return swatch.disabled; },
    set disabled(on) { swatch.disabled = on; if (on) close(); },
  };
}
