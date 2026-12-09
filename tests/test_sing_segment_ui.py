"""Regression tests for Sing segment/boundary bidirectional sync, marker highlight, dropdown stability, and i18n."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SING_DIR = ROOT / "web" / "sing"

pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="node not available")


def _run_node(script: str) -> None:
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", script, str(SING_DIR)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert proc.returncode == 0, f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"


def test_sing_segment_boundary_bidirectional_sync_and_css() -> None:
    _run_node(
        r"""
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const singDir = process.argv[1];

// Verify CSS specificity & active marker rules exist in style.css
const css = fs.readFileSync(path.join(singDir, 'style.css'), 'utf8');
assert.ok(css.includes('#segment-timeline .segment-marker{'), 'Missing #segment-timeline .segment-marker reset rule');
assert.ok(css.includes('#segment-timeline .segment-marker.selected{'), 'Missing #segment-timeline .segment-marker.selected rule');

// Minimal DOM & browser environment mock before importing i18n / recording-segment-ui
class FakeClassList {
  constructor(el) { this.el = el; this.set = new Set(); }
  add(...tokens) { tokens.forEach((t) => t && this.set.add(t)); this._sync(); }
  remove(...tokens) { tokens.forEach((t) => this.set.delete(t)); this._sync(); }
  toggle(token, force) {
    const on = force === undefined ? !this.set.has(token) : !!force;
    if (on) this.set.add(token); else this.set.delete(token);
    this._sync();
    return on;
  }
  contains(token) { return this.set.has(token); }
  _sync() { this.el._className = [...this.set].join(' '); }
  setFromString(val) {
    this.set = new Set(String(val || '').split(/\s+/).filter(Boolean));
    this.el._className = [...this.set].join(' ');
  }
}

class FakeElement {
  constructor(tag = 'div', id = '') {
    this.tagName = tag.toUpperCase();
    this.id = id;
    this.children = [];
    this.parentElement = null;
    this.dataset = {};
    this.style = {};
    this.attributes = new Map();
    this.listeners = new Map();
    this._className = '';
    this.classList = new FakeClassList(this);
    this._value = '';
    this.textContent = '';
    this.hidden = false;
    this.disabled = false;
    this.checked = false;
  }
  get className() { return this._className; }
  set className(val) { this.classList.setFromString(val); }
  get value() {
    if (this.tagName === 'SELECT' && this.children.length) {
      if (this.children.some((c) => c.value === this._value)) return this._value;
    }
    return this._value;
  }
  set value(v) { this._value = String(v); }
  get options() { return this.children.filter((c) => c.tagName === 'OPTION'); }
  append(...nodes) {
    for (const n of nodes) {
      if (typeof n === 'object' && n) {
        n.parentElement = this;
        this.children.push(n);
      }
    }
  }
  replaceChildren(...nodes) {
    this.children.forEach((c) => { if (c) c.parentElement = null; });
    this.children = [];
    this.append(...nodes);
  }
  before() {}
  after() {}
  setAttribute(k, v) { this.attributes.set(k, String(v)); }
  getAttribute(k) { return this.attributes.has(k) ? this.attributes.get(k) : null; }
  removeAttribute(k) { this.attributes.delete(k); }
  hasAttribute(k) { return this.attributes.has(k); }
  addEventListener(type, fn) {
    if (!this.listeners.has(type)) this.listeners.set(type, []);
    this.listeners.get(type).push(fn);
  }
  dispatchClick() { this.onclick?.({}); }
  dispatchInput(val) {
    if (val !== undefined) this.value = val;
    this.oninput?.({});
  }
  dispatchChange(val) {
    if (val !== undefined) this.value = val;
    this.onchange?.({});
  }
  querySelector(sel) {
    const m = sel.match(/^option\[value="([^"]*)"\]$/);
    if (m) return this.options.find((o) => o.value === m[1]) || null;
    return null;
  }
  querySelectorAll() { return []; }
  checkValidity() { return true; }
  reportValidity() {}
  pause() {}
  load() {}
  play() { return Promise.resolve(); }
}

const byId = new Map();
const reg = (id, tag = 'div') => {
  const el = new FakeElement(tag, id);
  if (id) byId.set(id, el);
  return el;
};

const layoutParent = reg('main-layout');
const playerSection = reg('player-section');
playerSection.parentElement = layoutParent;
const segmentSection = reg('segment-section');
segmentSection.parentElement = playerSection;

for (const id of [
  'open', 'whole', 'tools', 'side', 'player-tools', 'transport', 'mode-label', 'song', 'seek', 'position',
  'selected-summary', 'timeline', 'status', 'clear-result', 'balance-help', 'voice-value',
  'backing-value', 'stop', 'download', 'export', 'delete-song-takes', 'record',
  'use-original', 'listen-selected', 'delete-selected', 'take-count', 'take-info', 'coverage',
  'loop', 'original-count', 'original-ranges', 'original-help', 'original-current',
  'original-add', 'earlier', 'later', 'boundary-play', 'merge', 'merge-all', 'undo',
  'play', 'split', 'compose', 'join', 'record-settings', 'offset',
]) reg(`segment-${id}`, 'div');

for (const id of ['voice-level', 'backing-level', 'manual', 'allow-gaps', 'name', 'boundary-time', 'delay', 'preroll', 'original-start', 'original-end']) {
  reg(`segment-${id}`, 'input');
}
reg('segment-delay', 'input').value = '0';
reg('segment-preroll', 'input').value = '5';
reg('segment-step', 'select').value = '0.1';
reg('segment-tail', 'select').value = '2';
reg('segment-part', 'select');
reg('segment-boundary', 'select');
reg('segment-take', 'select');
reg('segment-take-mode-selected', 'select').value = 'mix';
const guideSel = reg('segment-guide-mode', 'select');
for (const v of ['original', 'lead', 'backing']) {
  const o = new FakeElement('option'); o.value = v; o.textContent = v; guideSel.append(o);
}
guideSel.value = 'original';
reg('segment-original-mode', 'select').value = 'duet';
const outSel = reg('segment-output', 'select');
const optMix = new FakeElement('option'); optMix.value = 'mix'; optMix.textContent = 'mix';
const optNoBack = new FakeElement('option'); optNoBack.value = 'mix-nobacking'; optNoBack.textContent = 'nobacking';
outSel.append(optMix, optNoBack);
outSel.value = 'mix';
reg('segment-audio', 'audio');
reg('segment-take-audio', 'audio');

const docListeners = new Map();
const winListeners = new Map();

globalThis.Option = function(text, value) {
  const o = new FakeElement('option');
  o.textContent = text;
  o.value = value ?? text;
  return o;
};
globalThis.document = {
  readyState: 'loading',
  documentElement: new FakeElement('html'),
  getElementById: (id) => byId.get(id) || null,
  createComment: () => new FakeElement('#comment'),
  createElement: (tag) => new FakeElement(tag),
  querySelectorAll: () => [],
  addEventListener: (t, fn) => {
    if (!docListeners.has(t)) docListeners.set(t, []);
    docListeners.get(t).push(fn);
  },
};
globalThis.window = {
  addEventListener: (t, fn) => {
    if (!winListeners.has(t)) winListeners.set(t, []);
    winListeners.get(t).push(fn);
  },
  confirm: () => true,
};
globalThis.location = { origin: 'http://localhost' };
const storageMap = new Map();
globalThis.localStorage = {
  getItem: (k) => storageMap.has(k) ? storageMap.get(k) : null,
  setItem: (k, v) => storageMap.set(k, String(v)),
  key: (i) => [...storageMap.keys()][i] ?? null,
  get length() { return storageMap.size; },
};

const { createSegmentRecording } = await import(pathToFileURL(path.join(singDir, 'recording-segment-ui.mjs')).href);
const { segmentDraft, splitSegment, formatSegmentTime: fmt } = await import(pathToFileURL(path.join(singDir, 'recording-segments.mjs')).href);
const { translateMessage } = await import(pathToFileURL(path.join(singDir, 'i18n.mjs')).href);

// Build a 10-segment draft (~290s song, matches screenshot scale)
const ref = { cacheId: 'song_test_0', title: 'Test Song', duration: 290, hasPreview: true };
const draft = segmentDraft(ref);
const cuts = [22.1, 45.2, 72.3, 108.4, 148.061, 174.601, 205.0, 232.0, 260.808];
for (const c of cuts) splitSegment(draft, c);
assert.equal(draft.parts.length, 10);

storageMap.set(`karaoke.segment-draft.v1.${ref.cacheId}`, JSON.stringify({ ...draft, undoHistory: [], savedAt: Date.now() }));
storageMap.set(`karaoke.segment-selection.v1.${ref.cacheId}`, draft.parts[8].id); // 9th segment

const ui = createSegmentRecording({
  reference: () => ref,
  canEnter: () => true,
  changed: () => {},
  pauseOther: () => {},
  player: () => ({ getCurrentTime: () => 0, pauseVideo: () => {}, playVideo: () => {}, seekTo: () => {}, getPlayerState: () => 2 }),
  micReady: () => false,
  startMic: async () => {},
  stopMic: async () => {},
  loadStem: async () => new ArrayBuffer(0),
  recording: {
    store: { list: async () => [] },
    balanceSettings: () => ({ manual: false, voice: 75, backing: 45 }),
    setBalanceSettings: () => {},
    clearPreview: () => {},
    prepare: async () => {},
    stop: async () => null,
    refresh: async () => {},
    playerState: () => {},
  },
});

ui.referenceChanged();
ui.enter();

const blocks = () => byId.get('segment-timeline').children.filter((c) => c.classList.contains('segment-block'));
const markers = () => byId.get('segment-timeline').children.filter((c) => c.classList.contains('segment-marker'));
const partSel = byId.get('segment-part');
const bndSel = byId.get('segment-boundary');
const nameInp = byId.get('segment-name');
const bndTime = byId.get('segment-boundary-time');

// Scenario 3: selection restored -> both part (index 8 = 第 9 段) and boundary (9) synced!
assert.equal(partSel.value, '8');
assert.equal(nameInp.value, '第 9 段');
assert.equal(bndSel.value, '9');
assert.equal(bndTime.value, fmt(draft.parts[9].start));
assert.equal(markers()[8].classList.contains('selected'), true);
assert.equal(markers()[8].getAttribute('aria-pressed'), 'true');

// Scenario 1: Segment -> Boundary sync
// Clicking block 6 (index 5) must update boundary from 9 to 6 and boundary-time to parts[6].start
blocks()[5].dispatchClick();
assert.equal(partSel.value, '5');
assert.equal(nameInp.value, '第 6 段');
assert.equal(bndSel.value, '6');
assert.equal(bndTime.value, fmt(draft.parts[6].start));
assert.equal(markers().filter((m) => m.classList.contains('selected')).length, 1);
assert.equal(markers()[5].classList.contains('selected'), true);
assert.equal(markers()[5].getAttribute('aria-pressed'), 'true');
assert.equal(markers()[8].classList.contains('selected'), false);

// Selecting last segment (第 10 段, index 9) clamps boundary to 9
partSel.dispatchChange('9');
assert.equal(partSel.value, '9');
assert.equal(nameInp.value, '第 10 段');
assert.equal(bndSel.value, '9');
assert.equal(bndTime.value, fmt(draft.parts[9].start));

// Selecting first segment (第 1 段, index 0) sets boundary to 1
partSel.dispatchInput('0');
assert.equal(partSel.value, '0');
assert.equal(bndSel.value, '1');
assert.equal(bndTime.value, fmt(draft.parts[1].start));

// Scenario 2: Boundary -> Segment sync
// Reset to segment 9 / boundary 9, then switch #segment-boundary to '6'
partSel.dispatchChange('8');
assert.equal(bndSel.value, '9');
bndSel.dispatchChange('6');
assert.equal(bndSel.value, '6');
assert.equal(partSel.value, '5');
assert.equal(nameInp.value, '第 6 段');
assert.equal(bndTime.value, fmt(draft.parts[6].start));
assert.equal(blocks()[5].classList.contains('selected'), true);
assert.equal(markers()[5].classList.contains('selected'), true);

// Stepping boundary 9 -> 8 jumps to 第 8 段 (index 7)
partSel.dispatchChange('8');
assert.equal(bndSel.value, '9');
bndSel.dispatchInput('8');
assert.equal(bndSel.value, '8');
assert.equal(partSel.value, '7');
assert.equal(nameInp.value, '第 8 段');

// Clicking timeline marker #3 jumps to 第 3 段 (index 2) and boundary 3
markers()[2].dispatchClick();
assert.equal(bndSel.value, '3');
assert.equal(partSel.value, '2');
assert.equal(nameInp.value, '第 3 段');
assert.equal(markers()[2].classList.contains('selected'), true);

// Scenario 4: Dropdown stability when playerState(1) triggers render()
const boundaryOptsBefore = [...bndSel.options];
ui.playerState(1);
const boundaryOptsAfter = [...bndSel.options];
assert.equal(boundaryOptsAfter.length, boundaryOptsBefore.length);
for (let k = 0; k < boundaryOptsBefore.length; k++) {
  assert.strictEqual(boundaryOptsAfter[k], boundaryOptsBefore[k], `boundary option ${k} was unnecessarily rebuilt`);
}

// Scenario 5: i18n translation for new boundary label format
assert.equal(translateMessage('6（第 6／7 段）｜02:54.601', 'en'), '6 (Seg 6/7) | 02:54.601');

// Clean up timer so Node exits immediately
for (const fn of winListeners.get('pagehide') || []) fn();
"""
    )


def test_sing_post_audio_prominent_player_box_and_i18n() -> None:
    _run_node(
        r"""
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const singDir = process.argv[1];
const html = fs.readFileSync(path.join(singDir, 'index.html'), 'utf8');
const css = fs.readFileSync(path.join(singDir, 'style.css'), 'utf8');
const postJs = fs.readFileSync(path.join(singDir, 'recording-post.mjs'), 'utf8');

for (const id of ['post-audio-box', 'post-audio-badge', 'post-audio-title', 'post-audio', 'post-audio-note']) {
  assert.ok(html.includes(`id="${id}"`), `Missing #${id} in web/sing/index.html`);
}
for (const token of ['#post-audio-box{', '#post-audio-box.is-fresh{', '#post-audio-box.is-playing{', '@keyframes post-audio-ready{', 'prefers-reduced-motion']) {
  assert.ok(css.includes(token), `Missing ${token} in web/sing/style.css`);
}
assert.ok(postJs.includes('function showPostAudio('), 'Missing showPostAudio helper in recording-post.mjs');
assert.ok(postJs.includes("scrollIntoView({behavior:'smooth',block:'center'})"), 'Missing smooth scrollIntoView in showPostAudio');
assert.ok(postJs.includes('focus?.({preventScroll:true})'), 'Missing focus({preventScroll:true}) in showPostAudio');
assert.ok(postJs.includes('fresh:true,scroll:true'), 'Missing fresh/scroll flags after post-remix save');
assert.ok(postJs.includes("box.classList.remove('is-fresh','is-playing')"), 'clearAudio must reset post-audio-box state');

const { translateMessage } = await import(pathToFileURL(path.join(singDir, 'i18n.mjs')).href);
assert.equal(translateMessage('成品試聽', 'en'), 'Mix preview');
assert.equal(translateMessage('✨ 合成完成 · 立即試聽成品', 'en'), '✨ Mix rendered · Play below to audition');
assert.equal(translateMessage('▶ 成品試聽', 'en'), '▶ Full mix preview');
assert.equal(translateMessage('▶ 純人聲試聽', 'en'), '▶ Vocals-only preview');
"""
    )
