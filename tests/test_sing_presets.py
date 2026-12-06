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


def test_sing_auto_rescue_dsp() -> None:
    _run_node(
        r"""
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const singDir = process.argv[1];
const repair = await import(pathToFileURL(path.join(singDir, 'recording-repair.mjs')).href);
const soften = await import(pathToFileURL(path.join(singDir, 'recording-soften.mjs')).href);
const audition = await import(pathToFileURL(path.join(singDir, 'recording-audition.mjs')).href);
const i18n = await import(pathToFileURL(path.join(singDir, 'i18n-catalog.mjs')).href);

// 1. HTML checkboxes, settings normalization, filename suffix, A/B diffs, and i18n
const html = fs.readFileSync(path.join(singDir, 'index.html'), 'utf8');
assert.ok(html.includes('id="post-rescue-panel"'), 'Missing collapsible #post-rescue-panel');
for (const opt of repair.rescueOptions) {
  assert.ok(html.includes(`id="post-rescue-${opt.id}"`), `Missing checkbox #post-rescue-${opt.id}`);
}
const allOff = soften.vocalEffects({ rescue: Object.fromEntries(repair.rescueOptions.map((o) => [o.key, false])) });
assert.equal(allOff.rescue, undefined, 'All-false rescue must omit the rescue key');

const withHarsh = soften.vocalEffects({ rescue: { harshHighs: true, loudPeaks: true } });
assert.deepEqual(withHarsh.rescue, { harshHighs: true, loudPeaks: true, weakNotes: false, muddyBoxy: false, plosives: false });
const sfx = soften.recordingEffectsSuffix({ vocalEffects: withHarsh, postVolume: {} });
assert.ok(sfx.includes('補救_高音消刺+爆音壓穩'), sfx);

const diffs = audition.settingDifferences(
  { effects: { rescue: { harshHighs: true } } },
  { effects: {} },
);
assert.ok(diffs.some((d) => d.label === '高音刺耳緊繃自動消刺' && d.a === '開啟' && d.b === '關閉'));

for (const key of [
  '🩺 常見瑕疵自動補救（打勾自動偵測）',
  '高音刺耳緊繃自動消刺',
  '高音爆大聲自動壓穩',
  '小聲句尾／氣虛自動補亮',
  '鼻音／胸悶混濁自動消悶',
  '低頻噴麥／噗噗聲自動消除',
  '全部取消勾選',
]) {
  assert.ok(typeof i18n.messages[key] === 'string' && i18n.messages[key].length > 0, `Missing i18n: ${key}`);
}

// 2. Synthetic 48 kHz audio verification for all 5 adaptive DSP toggles
const fsHz = 48000;
const makeSignal = (durSec, fn) => {
  const buf = new Float32Array(Math.round(durSec * fsHz));
  for (let i = 0; i < buf.length; i++) buf[i] = fn(i / fsHz);
  return buf;
};
const rmsDb = (arr, s0, s1) => {
  const a = Math.round(s0 * fsHz), b = Math.round(s1 * fsHz);
  let sum = 0;
  for (let i = a; i < b; i++) sum += arr[i] * arr[i];
  return 20 * Math.log10(Math.max(1e-8, Math.sqrt(sum / Math.max(1, b - a))));
};
const synthVoice = (t, f0, amp) => amp * (0.7 * Math.sin(2 * Math.PI * f0 * t) + 0.3 * Math.sin(4 * Math.PI * f0 * t));

// 2a. harshHighs: attenuates loud 3.2 kHz shrill spike, spares normal 300 Hz verse & 10 kHz air
{
  const sig = makeSignal(2.2, (t) => {
    if (t < 1.1) return synthVoice(t, 300, 0.08);
    if (t < 1.7) return synthVoice(t, 300, 0.08) + 0.16 * Math.sin(2 * Math.PI * 3200 * t);
    return synthVoice(t, 300, 0.08) + 0.04 * Math.sin(2 * Math.PI * 10000 * t);
  });
  const res = repair.repairChannels([sig], fsHz, { rescue: { harshHighs: true } });
  const out = res.channels[0];
  const verseDrop = rmsDb(sig, 0.2, 0.9) - rmsDb(out, 0.2, 0.9);
  const harshDrop = rmsDb(sig, 1.2, 1.6) - rmsDb(out, 1.2, 1.6);
  const airDelta = Math.abs(rmsDb(out, 1.85, 2.1) - rmsDb(sig, 1.85, 2.1));
  assert.ok(Math.abs(verseDrop) < 0.6, `harshHighs altered clean verse by ${verseDrop} dB`);
  assert.ok(harshDrop >= 2.5, `harshHighs attenuation too small: ${harshDrop} dB`);
  assert.ok(airDelta < 0.8, `harshHighs muffled 10 kHz air tail by ${airDelta} dB`);
}

// 2a-2. harshHighs throat squeeze (1.0-2.1 kHz): relieves pinched mid-high push + momentary step-back cushion
{
  const sig = makeSignal(2.0, (t) => {
    if (t < 1.1) return synthVoice(t, 300, 0.08);
    return 0.045 * Math.sin(2 * Math.PI * 300 * t) + 0.14 * Math.sin(2 * Math.PI * 1500 * t);
  });
  const res = repair.repairChannels([sig], fsHz, { rescue: { harshHighs: true } });
  const out = res.channels[0];
  const verseDrop = Math.abs(rmsDb(sig, 0.2, 0.9) - rmsDb(out, 0.2, 0.9));
  const squeezeDrop = rmsDb(sig, 1.25, 1.75) - rmsDb(out, 1.25, 1.75);
  assert.ok(verseDrop < 0.6, `harshHighs squeeze relief altered relaxed verse by ${verseDrop} dB`);
  assert.ok(squeezeDrop >= 2.0, `harshHighs throat squeeze relief too small: ${squeezeDrop} dB`);
}

// 2b. loudPeaks & weakNotes: tames +10 dB burst, lifts -10 dB pitched ending, leaves normal verse & silence intact
{
  const sig = makeSignal(2.4, (t) => {
    if (t < 0.9) return synthVoice(t, 330, 0.08);
    if (t < 1.4) return synthVoice(t, 330, 0.28);
    if (t < 2.0) return synthVoice(t, 330, 0.025);
    return 0;
  });
  const res = repair.repairChannels([sig], fsHz, { rescue: { loudPeaks: true, weakNotes: true } });
  const out = res.channels[0];
  const normalDelta = Math.abs(rmsDb(out, 0.2, 0.7) - rmsDb(sig, 0.2, 0.7));
  const peakDrop = rmsDb(sig, 1.0, 1.3) - rmsDb(out, 1.0, 1.3);
  const weakLift = rmsDb(out, 1.55, 1.9) - rmsDb(sig, 1.55, 1.9);
  const silenceOut = rmsDb(out, 2.15, 2.35);
  assert.ok(normalDelta < 0.6, `loudPeaks/weakNotes changed normal phrase by ${normalDelta} dB`);
  assert.ok(peakDrop >= 3.0, `loudPeaks attenuation too small: ${peakDrop} dB`);
  assert.ok(weakLift >= 1.5, `weakNotes lift too small: ${weakLift} dB`);
  assert.ok(silenceOut < -70, `weakNotes raised silence floor to ${silenceOut} dBFS`);
}

// 2c. muddyBoxy: attenuates 300 Hz excess mud while sparing clear 1.2 kHz voice
{
  const sig = makeSignal(1.8, (t) => {
    if (t < 0.9) return 0.08 * Math.sin(2 * Math.PI * 1200 * t);
    return 0.16 * Math.sin(2 * Math.PI * 300 * t) + 0.03 * Math.sin(2 * Math.PI * 1200 * t);
  });
  const res = repair.repairChannels([sig], fsHz, { rescue: { muddyBoxy: true } });
  const out = res.channels[0];
  const cleanDelta = Math.abs(rmsDb(out, 0.2, 0.7) - rmsDb(sig, 0.2, 0.7));
  const mudDrop = rmsDb(sig, 1.05, 1.65) - rmsDb(out, 1.05, 1.65);
  assert.ok(cleanDelta < 0.5, `muddyBoxy changed clear 1.2 kHz phrase by ${cleanDelta} dB`);
  assert.ok(mudDrop >= 2.0, `muddyBoxy attenuation too small: ${mudDrop} dB`);
}

// 2d. plosives: suppresses 70 Hz sub-bass pop burst while sparing 440 Hz singing
{
  const sig = makeSignal(1.8, (t) => {
    if (t < 0.9) return synthVoice(t, 440, 0.08);
    return 0.25 * Math.sin(2 * Math.PI * 70 * t) + synthVoice(t, 440, 0.03);
  });
  const res = repair.repairChannels([sig], fsHz, { rescue: { plosives: true } });
  const out = res.channels[0];
  const cleanDelta = Math.abs(rmsDb(out, 0.2, 0.7) - rmsDb(sig, 0.2, 0.7));
  const popDrop = rmsDb(sig, 1.05, 1.65) - rmsDb(out, 1.05, 1.65);
  assert.ok(cleanDelta < 0.5, `plosives changed clean 440 Hz phrase by ${cleanDelta} dB`);
  assert.ok(popDrop >= 5.0, `plosives attenuation too small: ${popDrop} dB`);
}
"""
    )


def test_sing_audition_loudness_matching() -> None:
    _run_node(
        r"""
import assert from 'node:assert/strict';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const singDir = process.argv[1];
const audition = await import(pathToFileURL(path.join(singDir, 'recording-audition.mjs')).href);

const fsHz = 48000;
const mkBuf = (durSec, fn) => {
  const arr = new Float32Array(Math.round(durSec * fsHz));
  for (let i = 0; i < arr.length; i++) arr[i] = fn(i / fsHz);
  return {
    sampleRate: fsHz,
    numberOfChannels: 1,
    length: arr.length,
    getChannelData: () => arr,
  };
};

// 1. Unmatched always returns unity
const quiet = mkBuf(1.0, (t) => 0.1 * Math.sin(2 * Math.PI * 2000 * t));
const loud = mkBuf(1.0, (t) => 0.2 * Math.sin(2 * Math.PI * 2000 * t));
assert.deepEqual(audition.comparisonLevels([quiet, loud], false), [1, 1]);

// 2. Matched tones halve amplitude cleanly without boosting quiet clip above 1
const matchedLevels = audition.comparisonLevels([quiet, loud], true);
assert.equal(matchedLevels[0], 1);
assert.ok(Math.abs(matchedLevels[1] - 0.5) < 0.02, `Expected ~0.5, got ${matchedLevels[1]}`);

// 3. K-weighting prioritizes 2.5 kHz vocal presence over equal-RMS 80 Hz sub-bass
const sub = mkBuf(1.0, (t) => 0.1 * Math.sin(2 * Math.PI * 80 * t));
const pres = mkBuf(1.0, (t) => 0.1 * Math.sin(2 * Math.PI * 2500 * t));
const kLevels = audition.comparisonLevels([sub, pres], true);
assert.equal(kLevels[0], 1);
assert.ok(kLevels[1] < 0.7, `K-weighted pres attenuation expected < 0.7, got ${kLevels[1]}`);

// 4. Relative gating ignores leading/trailing silence padding
const padded = mkBuf(1.5, (t) => (t >= 0.5 ? 0.1 * Math.sin(2 * Math.PI * 2000 * t) : 0));
const gateLevels = audition.comparisonLevels([quiet, padded], true);
assert.ok(Math.abs(gateLevels[0] - gateLevels[1]) < 0.05, `Silence gating skewed levels: ${gateLevels}`);
"""
    )

