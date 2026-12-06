"""Regression tests for Sing post-production presets, HTML slider alignment, and DSP graphs."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SING_DIR = ROOT / "web" / "sing"

pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="node not available")


def _run_node(script: str, *args: str) -> subprocess.CompletedProcess[str]:
    """Run an inline Node ESM check against `web/sing` and assert exit code 0."""
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", script, str(SING_DIR), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert proc.returncode == 0, f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
    return proc


def test_sing_mjs_syntax() -> None:
    mjs_files = sorted(SING_DIR.glob("*.mjs"))
    assert mjs_files, f"No .mjs files found in {SING_DIR}"
    for path in mjs_files:
        proc = subprocess.run(
            ["node", "--check", str(path)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        assert proc.returncode == 0, f"{path.name}: {proc.stderr}"


def test_sing_presets_and_scenes_dom_roundtrip() -> None:
    _run_node(
        r"""
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const singDir = process.argv[1];
const soften = await import(pathToFileURL(path.join(singDir, 'recording-soften.mjs')).href);
const scenes = await import(pathToFileURL(path.join(singDir, 'recording-scenes.mjs')).href);
const audition = await import(pathToFileURL(path.join(singDir, 'recording-audition.mjs')).href);
const i18n = await import(pathToFileURL(path.join(singDir, 'i18n-catalog.mjs')).href);

const html = fs.readFileSync(path.join(singDir, 'index.html'), 'utf8');
const ranges = {};
for (const m of html.matchAll(/<input\b[^>]*\bid="(post-[^"]+)"[^>]*>/g)) {
  const tag = m[0];
  const minM = tag.match(/\bmin="([^"]+)"/), maxM = tag.match(/\bmax="([^"]+)"/), stepM = tag.match(/\bstep="([^"]+)"/);
  if (minM && maxM && stepM) {
    ranges[m[1]] = { min: Number(minM[1]), max: Number(maxM[1]), step: Number(stepM[1]) };
  }
}
const selects = {};
for (const m of html.matchAll(/<select\b[^>]*\bid="(post-[^"]+)"[^>]*>([\s\S]*?)<\/select>/g)) {
  selects[m[1]] = new Set(Array.from(m[2].matchAll(/<option\b[^>]*\bvalue="([^"]*)"/g), (o) => o[1]));
}

const snap = (id, val) => {
  const spec = ranges[id];
  assert.ok(spec, `Missing <input> spec for #${id}`);
  const clamped = Math.min(spec.max, Math.max(spec.min, val));
  return Number((spec.min + Math.round((clamped - spec.min) / spec.step) * spec.step).toFixed(6));
};

// 1. studioMasterPresets uniqueness, select options, i18n, and DOM round-trip
const presetEntries = Object.entries(scenes.studioMasterPresets);
assert.ok(presetEntries.length >= 10, `Expected >= 10 presets, got ${presetEntries.length}`);
const uniqueNormalized = new Set();
for (const [key, preset] of presetEntries) {
  const recipe = soften.vocalEffects(preset.effects);
  assert.equal(recipe.version, 1, key);
  uniqueNormalized.add(JSON.stringify(recipe));

  assert.equal(typeof i18n.messages[preset.label], 'string', `Missing i18n label: ${key}`);
  assert.ok(i18n.messages[preset.label].length > 0, `Empty i18n label: ${key}`);
  assert.equal(typeof i18n.messages[preset.help], 'string', `Missing i18n help: ${key}`);
  assert.ok(i18n.messages[preset.help].length > 0, `Empty i18n help: ${key}`);

  const c = recipe.cleanup ?? { noise: 0, deess: 0, deessHz: 6000, breath: 0 };
  const p = recipe.pitchCorrection ?? { amount: 0, target: 'chromatic', speedMs: 120, preserveVibrato: true };
  const e = recipe.echo ?? { amount: 0, timeMs: 300, repeats: 3, feedback: 40, pingPong: false };
  const prof = soften.reverbProfile(recipe.reverbOptions);

  assert.ok(selects['post-compression'].has(recipe.compression), `${key}: invalid compression ${recipe.compression}`);
  assert.ok(selects['post-reverb-space'].has(prof.space), `${key}: invalid space ${prof.space}`);
  assert.ok(selects['post-pitch-target'].has(p.target), `${key}: invalid pitch target ${p.target}`);
  assert.ok(selects['post-softening'].has(preset.softening ?? 'off'), `${key}: invalid softening ${preset.softening}`);

  const domEcho = {
    amount: snap('post-echo-amount', e.amount),
    timeMs: snap('post-echo-time', e.timeMs),
    repeats: snap('post-echo-repeats', e.repeats),
    feedback: snap('post-echo-feedback', e.feedback),
    pingPong: !!e.pingPong,
  };
  const customEcho = domEcho.amount || domEcho.timeMs !== 300 || domEcho.repeats !== 3 || domEcho.feedback !== 40 || domEcho.pingPong;
  const readBack = soften.vocalEffects({
    cleanup: {
      noise: snap('post-noise', c.noise),
      deess: snap('post-deess', c.deess),
      deessHz: snap('post-deess-hz', c.deessHz),
      breath: snap('post-breath', c.breath),
    },
    pitchCorrection: {
      amount: snap('post-pitch-correction', p.amount),
      target: p.target,
      speedMs: snap('post-pitch-speed', p.speedMs),
      preserveVibrato: !!p.preserveVibrato,
    },
    hpfHz: snap('post-hpf', recipe.hpfHz ?? 0),
    clarity: snap('post-clarity', recipe.clarity ?? 0),
    warmth: snap('post-warmth', recipe.warmth ?? 0),
    deharsh: snap('post-deharsh', recipe.deharsh ?? 0),
    punch: snap('post-punch', recipe.punch ?? 0),
    air: snap('post-air', recipe.air ?? 0),
    doubler: snap('post-doubler', recipe.doubler ?? 0),
    ducking: snap('post-ducking', recipe.ducking ?? 0),
    normalize: !!recipe.normalize,
    eq: {
      low: snap('post-eq-low', recipe.eq.low),
      mid: snap('post-eq-mid', recipe.eq.mid),
      high: snap('post-eq-high', recipe.eq.high),
    },
    compression: recipe.compression,
    reverb: snap('post-reverb', recipe.reverb),
    reverbOptions: {
      space: prof.space,
      decay: snap('post-reverb-decay', prof.decay),
      preDelayMs: snap('post-reverb-predelay', prof.preDelayMs),
    },
    reverbTone: {
      brightness: snap('post-reverb-brightness', recipe.reverbTone?.brightness ?? 0),
      width: snap('post-reverb-width', recipe.reverbTone?.width ?? 100),
    },
    ...(customEcho ? { echo: domEcho } : {}),
  });
  assert.equal(JSON.stringify(readBack), JSON.stringify(recipe), `Preset "${key}" failed DOM slider round-trip`);
}
assert.equal(uniqueNormalized.size, presetEntries.length, 'Two presets collided after vocalEffects() normalization');

// 2. recordingScenes DOM round-trip
for (const [key, scene] of Object.entries(scenes.recordingScenes)) {
  const e = scene.effects.echo ?? { amount: 0, timeMs: 300, repeats: 3, feedback: 40, pingPong: false };
  const prof = soften.reverbProfile(scene.effects.reverbOptions);
  assert.ok(selects['post-reverb-space'].has(prof.space), `Scene "${key}" invalid space ${prof.space}`);
  const readSpatial = {
    reverb: snap('post-reverb', scene.effects.reverb),
    reverbOptions: {
      space: prof.space,
      decay: snap('post-reverb-decay', prof.decay),
      preDelayMs: snap('post-reverb-predelay', prof.preDelayMs),
    },
    reverbTone: {
      brightness: snap('post-reverb-brightness', scene.effects.reverbTone?.brightness ?? 0),
      width: snap('post-reverb-width', scene.effects.reverbTone?.width ?? 100),
    },
    echo: {
      amount: snap('post-echo-amount', e.amount),
      timeMs: snap('post-echo-time', e.timeMs),
      repeats: snap('post-echo-repeats', e.repeats),
      feedback: snap('post-echo-feedback', e.feedback),
      pingPong: !!e.pingPong,
    },
  };
  assert.equal(scenes.matchingRecordingScene(readSpatial), key, `Scene "${key}" failed DOM slider round-trip`);
}

// 3. recordingEmotions DOM round-trip
for (const [key, emotion] of Object.entries(scenes.recordingEmotions)) {
  assert.ok(selects['post-compression'].has(emotion.compression), `Emotion "${key}" invalid compression`);
  assert.ok(selects['post-softening'].has(emotion.softening), `Emotion "${key}" invalid softening`);
  const round = {
    softening: emotion.softening,
    effects: {
      eq: {
        low: snap('post-eq-low', emotion.eq.low),
        mid: snap('post-eq-mid', emotion.eq.mid),
        high: snap('post-eq-high', emotion.eq.high),
      },
      compression: emotion.compression,
    },
  };
  assert.equal(scenes.matchingRecordingEmotion(round), key, `Emotion "${key}" failed round-trip`);
}

// 4. Range validation & A/B diff coverage for tone sliders
for (const field of ['clarity', 'warmth', 'deharsh', 'punch', 'air', 'doubler', 'ducking']) {
  assert.throws(() => soften.vocalEffects({ [field]: -1 }), `${field} should reject -1`);
  assert.throws(() => soften.vocalEffects({ [field]: 101 }), `${field} should reject 101`);
}
const abDiffs = audition.settingDifferences(
  { effects: scenes.studioMasterPresets.studio_warm_gemini.effects },
  { effects: scenes.studioMasterPresets.studio_silky_gemini.effects },
);
assert.ok(abDiffs.some((d) => d.label === '絲滑去刺耳／高音柔順' && d.a === '0%' && d.b === '80%'));
"""
    )


def test_sing_dsp_graph_and_disconnect() -> None:
    _run_node(
        r"""
import assert from 'node:assert/strict';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const singDir = process.argv[1];
const soften = await import(pathToFileURL(path.join(singDir, 'recording-soften.mjs')).href);
const scenes = await import(pathToFileURL(path.join(singDir, 'recording-scenes.mjs')).href);

function biquadCoeffs(type, f0, Q, gainDb, fs = 48000) {
  const w0 = (2 * Math.PI * f0) / fs;
  const cw = Math.cos(w0), sw = Math.sin(w0);
  const A = Math.pow(10, gainDb / 40);
  const alpha = sw / (2 * Math.max(1e-4, Q));
  let b0, b1, b2, a0, a1, a2;
  if (type === 'highpass') {
    b0 = (1 + cw) / 2; b1 = -(1 + cw); b2 = (1 + cw) / 2; a0 = 1 + alpha; a1 = -2 * cw; a2 = 1 - alpha;
  } else if (type === 'lowpass') {
    b0 = (1 - cw) / 2; b1 = 1 - cw; b2 = (1 - cw) / 2; a0 = 1 + alpha; a1 = -2 * cw; a2 = 1 - alpha;
  } else if (type === 'peaking') {
    b0 = 1 + alpha * A; b1 = -2 * cw; b2 = 1 - alpha * A; a0 = 1 + alpha / A; a1 = -2 * cw; a2 = 1 - alpha / A;
  } else if (type === 'lowshelf') {
    const sqA = Math.sqrt(A), alS = (sw / 2) * Math.sqrt((A + 1 / A) * (1 / 0.707 - 1) + 2), s2 = 2 * sqA * alS;
    b0 = A * ((A + 1) - (A - 1) * cw + s2); b1 = 2 * A * ((A - 1) - (A + 1) * cw); b2 = A * ((A + 1) - (A - 1) * cw - s2);
    a0 = (A + 1) + (A - 1) * cw + s2; a1 = -2 * ((A - 1) + (A + 1) * cw); a2 = (A + 1) + (A - 1) * cw - s2;
  } else if (type === 'highshelf') {
    const sqA = Math.sqrt(A), alS = (sw / 2) * Math.sqrt((A + 1 / A) * (1 / 0.707 - 1) + 2), s2 = 2 * sqA * alS;
    b0 = A * ((A + 1) + (A - 1) * cw + s2); b1 = -2 * A * ((A - 1) + (A + 1) * cw); b2 = A * ((A + 1) + (A - 1) * cw - s2);
    a0 = (A + 1) - (A - 1) * cw + s2; a1 = 2 * ((A - 1) - (A + 1) * cw); a2 = (A + 1) - (A - 1) * cw - s2;
  }
  return { b0: b0 / a0, b1: b1 / a0, b2: b2 / a0, a1: a1 / a0, a2: a2 / a0 };
}

function complexEval(c, freq, fs = 48000) {
  const w = (2 * Math.PI * freq) / fs;
  const zr = Math.cos(-w), zi = Math.sin(-w), z2r = Math.cos(-2 * w), z2i = Math.sin(-2 * w);
  const nr = c.b0 + c.b1 * zr + c.b2 * z2r, ni = c.b1 * zi + c.b2 * z2i;
  const dr = 1 + c.a1 * zr + c.a2 * z2r, di = c.a1 * zi + c.a2 * z2i;
  const den = dr * dr + di * di;
  return { r: (nr * dr + ni * di) / den, i: (ni * dr - nr * di) / den };
}

function measurePreset(effects) {
  const allNodes = [];
  const mk = (kind, extra = {}) => {
    const n = { kind, outputs: [], disconnectCount: 0, ...extra, connect(t) { this.outputs.push(t); return t; }, disconnect() { this.disconnectCount++; this.outputs.length = 0; } };
    allNodes.push(n);
    return n;
  };
  const ctx = {
    sampleRate: 48000,
    createGain: () => mk('gain', { gain: { value: 1, setValueAtTime() {}, linearRampToValueAtTime() {} } }),
    createBiquadFilter: () => mk('biquad', { type: 'lowpass', frequency: { value: 350 }, Q: { value: 1 }, gain: { value: 0 } }),
    createWaveShaper: () => mk('shaper', { curve: null, oversample: 'none' }),
    createDynamicsCompressor: () => mk('comp', { threshold: { value: -24 }, knee: { value: 12 }, ratio: { value: 4 }, attack: { value: 0.01 }, release: { value: 0.16 } }),
    createDelay: () => mk('delay', { delayTime: { value: 0 } }),
    createStereoPanner: () => mk('pan', { pan: { value: 0 } }),
  };
  const src = { kind: 'src', outputs: [], disconnected: false, connect(t) { this.outputs.push(t); return t; }, disconnect() { this.disconnected = true; this.outputs.length = 0; } };
  const recipe = soften.vocalEffects(effects);
  const res = soften.processedVoiceDry(ctx, src, recipe);

  const freqs = [185, 220, 1000, 3100, 3600, 10000];
  const resp = {};
  for (const f of freqs) {
    const memo = new Map([[src, { r: 1, i: 0 }]]);
    const parents = new Map();
    for (const n of [src, ...allNodes]) {
      for (const nxt of n.outputs) {
        if (!parents.has(nxt)) parents.set(nxt, []);
        if (!parents.get(nxt).includes(n)) parents.get(nxt).push(n);
      }
    }
    const getC = (n) => {
      if (memo.has(n)) return memo.get(n);
      let tr = 0, ti = 0;
      for (const p of (parents.get(n) || [])) {
        const pv = getC(p);
        tr += pv.r; ti += pv.i;
      }
      let out = { r: tr, i: ti };
      if (n.kind === 'gain') {
        const g = n.gain.value;
        out = { r: tr * g, i: ti * g };
      } else if (n.kind === 'shaper') {
        assert.ok(n.curve && n.curve.length === 2049 && n.curve.every(Number.isFinite));
        const slope = (n.curve[1025] - n.curve[1023]) / (2 / 1024);
        out = { r: tr * slope, i: ti * slope };
      } else if (n.kind === 'biquad') {
        const h = complexEval(biquadCoeffs(n.type, n.frequency.value, n.Q.value, n.gain.value, 48000), f, 48000);
        out = { r: tr * h.r - ti * h.i, i: tr * h.i + ti * h.r };
      }
      memo.set(n, out);
      return out;
    };
    const v = getC(res.output);
    resp[f] = Number((20 * Math.log10(Math.max(1e-6, Math.hypot(v.r, v.i)))).toFixed(2));
  }
  const rel = Object.fromEntries(Object.entries(resp).map(([k, v]) => [k, Number((v - resp[1000]).toFixed(2))]));
  const summary = {
    rel,
    comps: allNodes.filter((n) => n.kind === 'comp').map((n) => ({ threshold: n.threshold.value, ratio: n.ratio.value })),
    pans: allNodes.filter((n) => n.kind === 'pan').map((n) => n.pan.value),
    delays: allNodes.filter((n) => n.kind === 'delay').map((n) => n.delayTime.value),
  };
  res.disconnect();
  assert.ok(src.disconnected);
  assert.ok(allNodes.every((n) => n.disconnectCount === 1), 'Leaked disconnected node');
  return summary;
}

const measured = {};
for (const [key, preset] of Object.entries(scenes.studioMasterPresets)) {
  measured[key] = measurePreset(preset.effects);
}
const { studio_bright_gemini: b, studio_warm_gemini: w, studio_punch_gemini: p, studio_silky_gemini: s } = measured;
assert.ok(w.rel[185] - b.rel[185] >= 3.0);
assert.ok(b.rel[3600] - w.rel[3600] >= 5.0);
assert.ok(b.rel[3100] - s.rel[3100] >= 3.0);
assert.ok(s.rel[10000] - w.rel[10000] >= 4.5);
assert.ok(p.comps.some((c) => c.ratio === 10 && c.threshold === -36));
assert.deepEqual(p.delays, [0.019, 0.029]);
assert.deepEqual(p.pans, [-0.7, 0.7]);
"""
    )
