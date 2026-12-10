// Creative vocal special effects (off by default, single-select with intensity 0-100%, A/B & region-ready).
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

export const specialFxGroups = [
  { id: 'pitch', label: '電音與變聲類', items: ['autotune', 'robot', 'demon', 'chipmunk', 'deep', 'harmony_fifth'] },
  { id: 'vintage', label: '復古與器材模擬類', items: ['telephone', 'megaphone', 'vinyl', 'radio', 'cassette', 'intercom', 'toy', 'walkie'] },
  { id: 'digital', label: '搖滾、數位與律動類', items: ['bitcrusher', 'overdrive', 'tremolo', 'whisper'] },
  { id: 'space', label: '空間與夢幻氛圍類', items: ['space', 'angel', 'underwater', 'autopan'] },
  // [2026-12-10] Claude: ten more, all Web Audio except walkie's squelch (PCM, like radio's static).
  { id: 'venue', label: '迴音與場地類', items: ['ktv', 'bathroom', 'stadium', 'cave', 'slapback'] },
  { id: 'mod', label: '調變與濾波類', items: ['choir', 'phaser', 'autowah'] },
];

export const specialFxOrder = ['off', ...specialFxGroups.flatMap(g => g.items)];

export const pitchShiftFxTypes = ['demon', 'chipmunk', 'deep', 'harmony_fifth', 'angel'];
export const pitchSpecialFxTypes = ['autotune', ...pitchShiftFxTypes];
export const textureSpecialFxTypes = ['bitcrusher', 'vinyl', 'radio', 'walkie'];
export const pcmSpecialFxTypes = [...pitchSpecialFxTypes, ...textureSpecialFxTypes];

export const specialFxPresets = {
  off: {
    label: '關閉（原聲）',
    shortLabel: '關閉',
    help: '不使用特殊變聲效果，保留原始後製音色。',
  },
  autotune: {
    label: '⚡ 電音 Auto-Tune（硬切電子唱腔）',
    shortLabel: '電音Auto-Tune',
    help: '極速硬切最近半音並鎖平顫音，搭配電子高頻光澤與緊實動態，呈現流行電音／未來感唱腔。',
  },
  robot: {
    label: '🤖 機器人／賽博金屬音（Ring-Mod）',
    shortLabel: '機器人金屬',
    help: '環形調變與極短金屬梳狀共振，營造科幻機器人與賽博通訊感；強度控制乾濕比例以維持清晰咬字。',
  },
  demon: {
    label: '👹 惡魔低八度（巨人低音）',
    shortLabel: '惡魔低八度',
    help: '人聲精準降一個八度（-12 半音，維持原曲調性）並強化低頻厚重與微沙啞感，營造惡魔／巨人低音。',
  },
  chipmunk: {
    label: '🐿️ 花栗鼠高音（俏皮精靈）',
    shortLabel: '花栗鼠高音',
    help: '人聲精準升一個八度（+12 半音，維持原曲調性）搭配輕快明亮高頻，做出俏皮卡通與精靈變聲。',
  },
  deep: {
    label: '🎙️ 磁性低沉男聲（廣播低音）',
    shortLabel: '磁性低音',
    help: '在原聲底下揉入低通高純度低八度胸腔共鳴與暖管廣播 EQ，不走音即可呈現深沉磁性大叔音色。',
  },
  harmony_fifth: {
    label: '🎵 五度合音雙唱（雙人重唱）',
    shortLabel: '五度合音',
    help: '在主歌聲旁疊加精準五度（+7 半音）立體聲合聲，瞬間營造雙人重唱與副歌厚度。',
  },
  telephone: {
    label: '☎️ 復古電話／對講機（Lo-Fi）',
    shortLabel: '復古電話',
    help: '300 Hz–3.2 kHz 窄頻帶通搭配溫和過載飽和與緊湊動態，適合主歌反差或懷舊獨白段落。',
  },
  megaphone: {
    label: '📢 擴音大聲公／舞台喊麥',
    shortLabel: '擴音大聲公',
    help: '窄頻號角共振、非對稱粗獷過載與極短回彈，重現手持大聲公與現場喊麥穿透力。',
  },
  vinyl: {
    label: '📻 黑膠留聲機（復古唱片）',
    shortLabel: '黑膠留聲機',
    help: '溫暖中頻唱頭音色、慢速類比轉盤微飄移與隨歌聲浮現的細緻黑膠炒豆底韻。',
  },
  radio: {
    label: '📡 懷舊 AM 收音機',
    shortLabel: 'AM收音機',
    help: '520 Hz–2.6 kHz 極窄老收音機波段搭配微弱訊號起伏與輕柔電台沙沙底噪。',
  },
  cassette: {
    label: '📼 復古卡帶／Lo-Fi 磁帶',
    shortLabel: '復古卡帶',
    help: '柔和磁帶高頻滾降、暖飽和與雙頻 Wow/Flutter 磁帶微晃，呈現懷舊 Lo-Fi 錄音帶氛圍。',
  },
  intercom: {
    label: '🚉 車站廣播／校園司令台',
    shortLabel: '車站廣播',
    help: '廣播喇叭中頻聚焦加上三段公共空間金屬回彈，重現車站月台與校園司令台廣播感。',
  },
  bitcrusher: {
    label: '👾 8-Bit 遊戲機／數位顆粒（Bitcrusher）',
    shortLabel: '8-Bit遊戲機',
    help: '降取樣與位元深度量化，做出復古遊戲機與 Hyperpop 數位鋸齒顆粒感。',
  },
  overdrive: {
    label: '🎸 搖滾過載／沙啞嘶吼',
    shortLabel: '搖滾過載',
    help: '吉他音箱非對稱暖破音並保留 2.8 kHz 咬字清晰度，適合搖滾副歌與爆發沙啞唱腔。',
  },
  tremolo: {
    label: '〰️ 律動切片／顫音門控',
    shortLabel: '律動切片',
    help: '6 Hz 平滑節奏音量脈動結合微立體聲擺動，為電音與流行副歌增添鮮明律動感。',
  },
  whisper: {
    label: '🌬️ 氣音耳語／幽靈低語',
    shortLabel: '氣音耳語',
    help: '大幅削弱厚重基頻並突顯高頻氣息與寬立體聲微延遲，營造詭譎幽靈或貼耳氣音低語。',
  },
  space: {
    label: '🌌 迷幻太空／水下漂浮（Flanger）',
    shortLabel: '迷幻太空',
    help: 'LFO 雙聲道短延遲掃頻與立體聲反向展寬，讓歌聲如在太空或水下緩慢漂浮旋轉。',
  },
  angel: {
    label: '✨ 天使空靈合聲（高八度柔光）',
    shortLabel: '天使合聲',
    help: '在原聲上疊加柔和的高八度（+12 半音）空靈合聲、高頻仙氣光澤與立體聲微寬柔光。',
  },
  underwater: {
    label: '🌊 深海潛水／水底悶響',
    shortLabel: '深海潛水',
    help: '陡峭共振低通濾波結合緩慢水波掃頻，營造潛入深海或水底傳聲的夢幻悶響。',
  },
  autopan: {
    label: '🎧 8D 環繞／左右穿梭',
    shortLabel: '8D環繞',
    help: '歌聲以平滑軌跡在左右耳 360° 緩慢環繞游移並搭對側微空間反射，戴耳機立體感十足。',
  },
  toy: {
    label: '🧸 玩具小喇叭／音樂盒',
    shortLabel: '玩具小喇叭',
    help: '900 Hz–4.2 kHz 小喇叭頻寬＋2.3 kHz 塑膠外殼共振與小喇叭破音，像從玩具或音樂盒裡傳出的歌聲。',
  },
  walkie: {
    label: '📟 對講機通話（句尾「沙」一聲）',
    shortLabel: '對講機',
    help: '450 Hz–2.9 kHz 對講機窄頻與粗糙過載，每句唱完像放開通話鍵一樣補上一聲短促「沙」雜訊（需背景處理，試聽前會稍等一下）。',
  },
  ktv: {
    label: '🎤 KTV 卡拉OK 迴音',
    shortLabel: 'KTV迴音',
    help: '140 ms 經典卡拉 OK 回音一次次變暗重複＋包廂短反射，回到 KTV 包廂拿麥克風唱歌的熟悉感。',
  },
  bathroom: {
    label: '🛁 浴室唱歌（磁磚小空間）',
    shortLabel: '浴室唱歌',
    help: '6 條 8–19 ms 密集磁磚反射＋420 Hz 小空間共鳴，明亮短促的浴室殘響，唱起來特別有自信。',
  },
  stadium: {
    label: '🏟️ 體育場演唱會（遠場大回音）',
    shortLabel: '體育場回音',
    help: '230／470 ms 看台遠場回彈左右分開＋60 ms 預延遲的大空間長尾，像對著整座體育場開唱。',
  },
  cave: {
    label: '🕳️ 山洞迴響（深邃幽暗）',
    shortLabel: '山洞迴響',
    help: '60–100 ms 深沉岩壁反射＋高頻被岩壁吸收的暗色長尾與 190 ms 洞口回音，幽暗神秘。',
  },
  slapback: {
    label: '🎸 50 年代搖滾 Slapback（短促回音）',
    shortLabel: '50年代回音',
    help: '105 ms 單次短促回音＋磁帶機微過載與 350 Hz–4 kHz 頻寬，貓王時代搖滾與鄉村經典人聲。',
  },
  choir: {
    label: '👥 合唱團加厚（多聲部 Chorus）',
    shortLabel: '合唱團加厚',
    help: '4 組 18–35 ms 緩慢飄移的分身聲部左右散開，像一小群人跟你一起唱。',
  },
  phaser: {
    label: '🌀 相位漩渦（Phaser）',
    shortLabel: '相位漩渦',
    help: '6 級全通濾波以 0.4 Hz 緩慢掃動形成移動凹口，歌聲像在旋轉漩渦中，七〇年代迷幻搖滾色彩。',
  },
  autowah: {
    label: '🦆 自動哇音（Auto-Wah）',
    shortLabel: '自動哇音',
    help: '跟著歌聲大小即時開合的共振帶通濾波：唱大聲就「哇」地打開、唱小聲收回，放克律動感十足。',
  },
};

export function normalizeSpecialFx(value = {}) {
  const type = value?.type ?? 'off';
  if (!Object.hasOwn(specialFxPresets, type)) throw Error('無效的人聲特殊效果類型。');
  const rawAmount = value?.amount === undefined ? (type === 'off' ? 0 : 75) : value.amount;
  if (!Number.isFinite(rawAmount) || rawAmount < 0 || rawAmount > 100) {
    throw Error('特殊效果強度（%）需介於 0 與 100。');
  }
  return type === 'off' || rawAmount === 0 ? { type: 'off', amount: 0 } : { type, amount: rawAmount };
}

export function normalizeRegionSpecialFx(value = {}) {
  const type = value?.specialFx ?? 'inherit';
  if (type !== 'inherit' && !Object.hasOwn(specialFxPresets, type)) {
    throw Error('無效的區段特殊效果類型。');
  }
  const rawAmount = value?.specialFxAmount === undefined ? 75 : value.specialFxAmount;
  if (!Number.isFinite(rawAmount) || rawAmount < 0 || rawAmount > 100) {
    throw Error('區段特殊效果強度（%）需介於 0 與 100。');
  }
  if (type === 'inherit') return {};
  if (type === 'off' || rawAmount === 0) return { specialFx: 'off' };
  return { specialFx: type, specialFxAmount: rawAmount };
}

export function specialFxAt(recipe, time) {
  const hit = (recipe?.effectRegions ?? []).find(
    r => time >= r.start && time < r.end && r.specialFx && r.specialFx !== 'inherit',
  );
  if (hit) {
    return hit.specialFx === 'off'
      ? { type: 'off', amount: 0 }
      : { type: hit.specialFx, amount: hit.specialFxAmount ?? 75 };
  }
  return normalizeSpecialFx(recipe?.specialFx);
}

export function hasSpecialFxType(recipe, type) {
  const globalFx = normalizeSpecialFx(recipe?.specialFx);
  if (globalFx.type === type && globalFx.amount > 0) return true;
  return (recipe?.effectRegions ?? []).some(
    r => r.specialFx === type && (r.specialFxAmount ?? 75) > 0,
  );
}

export function hasAnySpecialFxIn(recipe, types) {
  const set = new Set(types);
  const globalFx = normalizeSpecialFx(recipe?.specialFx);
  if (set.has(globalFx.type) && globalFx.amount > 0) return true;
  return (recipe?.effectRegions ?? []).some(
    r => r.specialFx && set.has(r.specialFx) && (r.specialFxAmount ?? 75) > 0,
  );
}

export const hasAnyPitchSpecialFx = recipe => hasAnySpecialFxIn(recipe, pitchSpecialFxTypes);
export const hasAnyPitchShiftFx = recipe => hasAnySpecialFxIn(recipe, pitchShiftFxTypes);
export const hasAnyTextureSpecialFx = recipe => hasAnySpecialFxIn(recipe, textureSpecialFxTypes);
export const hasAnyPcmSpecialFx = recipe => hasAnySpecialFxIn(recipe, pcmSpecialFxTypes);

export function hasAnySpecialFx(recipe) {
  const globalFx = normalizeSpecialFx(recipe?.specialFx);
  if (globalFx.type !== 'off' && globalFx.amount > 0) return true;
  return (recipe?.effectRegions ?? []).some(
    r => r.specialFx && r.specialFx !== 'inherit' && r.specialFx !== 'off' && (r.specialFxAmount ?? 75) > 0,
  );
}

function softDriveCurve(drive) {
  const norm = Math.tanh(drive) || 1;
  return Float32Array.from({ length: 2049 }, (_, i) => {
    const x = i / 1024 - 1;
    return Math.tanh(drive * x) / norm;
  });
}

function asymmetricDriveCurve(drive) {
  const norm = Math.tanh(drive) || 1;
  return Float32Array.from({ length: 2049 }, (_, i) => {
    const x = i / 1024 - 1;
    return Math.tanh(drive * (x + 0.18 * x * x)) / norm;
  });
}

function specialFxStrength(recipe, type, time) {
  const fade = 0.015;
  const globalFx = normalizeSpecialFx(recipe?.specialFx);
  const globalWeight = globalFx.type === type ? globalFx.amount / 100 : 0;
  const overrides = (recipe?.effectRegions ?? []).filter(r => r.specialFx && r.specialFx !== 'inherit');
  if (!overrides.length) return globalWeight;

  // Smoothly crossfade 15 ms across override boundaries so texture switches stay click-free.
  let activeOverride = null;
  for (const r of overrides) {
    if (time >= r.start && time < r.end) {
      activeOverride = r;
      break;
    }
  }
  const regionWeight = activeOverride
    ? activeOverride.specialFx === type
      ? (activeOverride.specialFxAmount ?? 75) / 100
      : 0
    : globalWeight;

  for (const r of overrides) {
    const f = Math.min(fade, (r.end - r.start) / 3);
    if (f <= 0) continue;
    const rw = r.specialFx === type ? (r.specialFxAmount ?? 75) / 100 : 0;
    if (time >= r.start && time < r.start + f) {
      const k = (time - r.start) / f;
      return globalWeight * (1 - k) + rw * k;
    }
    if (time >= r.end - f && time < r.end) {
      const k = (r.end - time) / f;
      return globalWeight * (1 - k) + rw * k;
    }
  }
  return regionWeight;
}

export function applyBitcrusherChannels(channels, rate, recipe, shift = 0) {
  if (!hasSpecialFxType(recipe, 'bitcrusher')) return channels;
  const n = channels[0]?.length ?? 0;
  if (!n) return channels;
  return channels.map(src => {
    const dst = new Float32Array(n);
    let holdCounter = 0;
    let held = 0;
    for (let i = 0; i < n; i++) {
      const t = i / rate - shift;
      const s = clamp(specialFxStrength(recipe, 'bitcrusher', t), 0, 1);
      const x = src[i];
      if (s <= 1e-4) {
        dst[i] = x;
        holdCounter = 0;
        held = x;
        continue;
      }
      const step = Math.max(1, Math.round(1 + s * Math.round(rate / 4200)));
      const levels = Math.max(4, Math.round(2 ** (6.5 - 3.2 * s)));
      if (holdCounter <= 0) {
        const clampedX = clamp(x, -1, 1);
        held = Math.round(clampedX * levels) / levels;
        holdCounter = step;
      }
      holdCounter--;
      const wetMix = 0.85 * s;
      const out = x * (1 - wetMix) + held * wetMix;
      dst[i] = Number.isFinite(out) ? out : x;
    }
    return dst;
  });
}

function nextRand(state) {
  let x = state || 1;
  x ^= x << 13;
  x ^= x >>> 17;
  x ^= x << 5;
  return x >>> 0;
}

export function applyVinylCrackleChannels(channels, rate, recipe, shift = 0) {
  if (!hasSpecialFxType(recipe, 'vinyl')) return channels;
  const n = channels[0]?.length ?? 0;
  if (!n) return channels;
  const att = 1 - Math.exp(-1 / (rate * 0.015));
  const rel = 1 - Math.exp(-1 / (rate * 0.18));
  const lpA = 1 - Math.exp((-2 * Math.PI * 2200) / rate);
  const popDecay = Math.exp(-1 / (rate * 0.0018));
  const popProb = Math.min(0.05, 18 / rate);
  return channels.map((src, ch) => {
    const dst = new Float32Array(n);
    let rng = (0x9e3779b9 ^ ((ch + 1) * 0x85ebca6b)) >>> 0;
    let env = 0;
    let lpState = 0;
    let popEnv = 0;
    for (let i = 0; i < n; i++) {
      const t = i / rate - shift;
      const s = clamp(specialFxStrength(recipe, 'vinyl', t), 0, 1);
      const x = src[i];
      const absX = Math.abs(x);
      env += (absX - env) * (absX > env ? att : rel);
      const gate = clamp((env - 0.004) / 0.03, 0, 1);
      if (s <= 1e-4 || gate <= 1e-4) {
        dst[i] = x;
        lpState *= popDecay;
        popEnv *= popDecay;
        continue;
      }
      rng = nextRand(rng);
      const white = (rng / 0xffffffff) * 2 - 1;
      lpState += lpA * (white - lpState);
      rng = nextRand(rng);
      const u = rng / 0xffffffff;
      if (u < popProb) {
        rng = nextRand(rng);
        popEnv = ((rng / 0xffffffff) * 2 - 1) * (0.4 + 0.6 * u / popProb);
      } else {
        popEnv *= popDecay;
      }
      const tex = (0.008 * lpState + 0.045 * popEnv) * s * gate;
      const out = x + tex;
      dst[i] = Number.isFinite(out) ? out : x;
    }
    return dst;
  });
}

export function applyRadioStaticChannels(channels, rate, recipe, shift = 0) {
  if (!hasSpecialFxType(recipe, 'radio')) return channels;
  const n = channels[0]?.length ?? 0;
  if (!n) return channels;
  const att = 1 - Math.exp(-1 / (rate * 0.015));
  const rel = 1 - Math.exp(-1 / (rate * 0.16));
  const hpA = Math.exp((-2 * Math.PI * 800) / rate);
  const lpA = 1 - Math.exp((-2 * Math.PI * 2600) / rate);
  return channels.map((src, ch) => {
    const dst = new Float32Array(n);
    let rng = (0x9e3779b9 ^ ((ch + 1) * 0x85ebca6b)) >>> 0;
    let env = 0;
    let hpState = 0;
    let prevIn = 0;
    let lpState = 0;
    for (let i = 0; i < n; i++) {
      const t = i / rate - shift;
      const s = clamp(specialFxStrength(recipe, 'radio', t), 0, 1);
      const x = src[i];
      const absX = Math.abs(x);
      env += (absX - env) * (absX > env ? att : rel);
      const gate = clamp((env - 0.004) / 0.025, 0, 1);
      if (s <= 1e-4 || gate <= 1e-4) {
        dst[i] = x;
        hpState *= 0.9;
        lpState *= 0.9;
        prevIn = 0;
        continue;
      }
      rng = nextRand(rng);
      const white = (rng / 0xffffffff) * 2 - 1;
      hpState = hpA * (hpState + white - prevIn);
      prevIn = white;
      lpState += lpA * (hpState - lpState);
      const out = x + 0.014 * lpState * s * gate;
      dst[i] = Number.isFinite(out) ? out : x;
    }
    return dst;
  });
}

// [2026-12-10] Walkie-talkie: a faint hiss while singing, and a short burst of static ("squelch") when a line
// ends, as if the talk button were let go. The voice's envelope decides: after at least 0.25 s of singing, a
// gap of 0.12 s (longer than the gaps between words) fires one burst (0.15 s, fading), and the next burst waits
// for singing again. Silence before the first line and after a burst stays exactly 0. The Web Audio branch then
// band-limits it with the voice.
export function applyWalkieSquelchChannels(channels, rate, recipe, shift = 0) {
  if (!hasSpecialFxType(recipe, 'walkie')) return channels;
  const n = channels[0]?.length ?? 0;
  if (!n) return channels;
  const att = 1 - Math.exp(-1 / (rate * 0.01));
  const rel = 1 - Math.exp(-1 / (rate * 0.02));
  const needVoice = Math.round(rate * 0.25), needGap = Math.round(rate * 0.12), burstLen = Math.round(rate * 0.15);
  const hpA = Math.exp((-2 * Math.PI * 700) / rate);
  const lpA = 1 - Math.exp((-2 * Math.PI * 3000) / rate);
  // One envelope for all channels (the mono sum), so the bursts land at the same time left and right.
  const env = new Float32Array(n);
  let e = 0;
  for (let i = 0; i < n; i++) {
    let x = 0;
    for (const c of channels) x += Math.abs(c[i]);
    x /= channels.length;
    e += (x - e) * (x > e ? att : rel);
    env[i] = e;
  }
  const on = 0.012, off = 0.006;
  const burstAt = new Int32Array(n).fill(-1);       // sample index -> position inside a burst
  let voiced = 0, gap = 0, armed = false, singing = false;
  for (let i = 0; i < n; i++) {
    if (env[i] > on) singing = true;
    else if (env[i] < off) singing = false;
    if (singing) {
      voiced++;
      gap = 0;
      if (voiced >= needVoice) armed = true;
    } else {
      gap++;
      if (armed && gap === needGap) {
        for (let k = 0; k < burstLen && i + k < n; k++) burstAt[i + k] = k;
        armed = false;
        voiced = 0;
      }
      if (gap > needGap) voiced = 0;
    }
  }
  return channels.map((src, ch) => {
    const dst = new Float32Array(n);
    let rng = (0x51ed270b ^ ((ch + 1) * 0x27d4eb2f)) >>> 0;
    let hpState = 0, prevIn = 0, lpState = 0;
    for (let i = 0; i < n; i++) {
      const t = i / rate - shift;
      const s = clamp(specialFxStrength(recipe, 'walkie', t), 0, 1);
      const x = src[i];
      const hiss = clamp((env[i] - 0.004) / 0.03, 0, 1) * 0.005;
      const k = burstAt[i];
      const burst = k >= 0 ? 0.055 * Math.exp(-k / (rate * 0.05)) * Math.min(1, k / (rate * 0.003)) : 0;
      if (s <= 1e-4 || (hiss <= 0 && burst <= 0)) {
        dst[i] = x;
        hpState *= 0.9;
        lpState *= 0.9;
        prevIn = 0;
        continue;
      }
      rng = nextRand(rng);
      const white = (rng / 0xffffffff) * 2 - 1;
      hpState = hpA * (hpState + white - prevIn);
      prevIn = white;
      lpState += lpA * (hpState - lpState);
      const out = x + lpState * (hiss + burst) * 2.2 * s;
      dst[i] = Number.isFinite(out) ? out : x;
    }
    return dst;
  });
}

export function applyTextureFxChannels(channels, rate, recipe, shift = 0) {
  let out = applyBitcrusherChannels(channels, rate, recipe, shift);
  out = applyVinylCrackleChannels(out, rate, recipe, shift);
  out = applyRadioStaticChannels(out, rate, recipe, shift);
  out = applyWalkieSquelchChannels(out, rate, recipe, shift);
  return out;
}

export function attachSpecialFxStage(context, source, recipe, { timeOffset = 0, endLimit = Infinity } = {}) {
  if (!hasAnySpecialFx(recipe)) return { output: source, disconnect() {} };

  const nodes = [];
  const oscs = [];
  const track = (...items) => {
    nodes.push(...items);
    return items[items.length - 1];
  };
  const maxFreq = context.sampleRate * 0.44;
  const clampedFreq = f => Math.min(f, maxFreq);

  function buildBranch(input, type, amount) {
    const a = clamp(amount / 100, 0, 1);
    if (type === 'off' || a <= 0) return input;

    if (type === 'autotune') {
      const pres = context.createBiquadFilter();
      pres.type = 'peaking';
      pres.frequency.value = clampedFreq(3200);
      pres.Q.value = 1.1;
      pres.gain.value = 3.5 * a;

      const sheen = context.createBiquadFilter();
      sheen.type = 'highshelf';
      sheen.frequency.value = clampedFreq(8500);
      sheen.Q.value = 0.7;
      sheen.gain.value = 4.0 * a;

      const dry = context.createGain();
      dry.gain.value = 1 - 0.1 * a;
      const shaper = context.createWaveShaper();
      shaper.curve = softDriveCurve(1.9);
      shaper.oversample = '4x';
      const wet = context.createGain();
      wet.gain.value = 0.15 * a;
      const sum = context.createGain();

      // Omit DynamicsCompressorNode so Auto-Tune introduces 0 ms lookahead latency.
      const makeup = context.createGain();
      makeup.gain.value = 10 ** ((1.2 * a) / 20);

      input.connect(pres);
      pres.connect(sheen);
      sheen.connect(dry);
      dry.connect(sum);
      sheen.connect(shaper);
      shaper.connect(wet);
      wet.connect(sum);
      sum.connect(makeup);
      track(pres, sheen, dry, shaper, wet, sum, makeup);
      return makeup;
    }

    if (type === 'demon') {
      const lowShelf = context.createBiquadFilter();
      lowShelf.type = 'lowshelf';
      lowShelf.frequency.value = clampedFreq(140);
      lowShelf.Q.value = 0.7;
      lowShelf.gain.value = 5.5 * a;

      const lowMid = context.createBiquadFilter();
      lowMid.type = 'peaking';
      lowMid.frequency.value = clampedFreq(280);
      lowMid.Q.value = 1.0;
      lowMid.gain.value = 2.5 * a;

      const lp = context.createBiquadFilter();
      lp.type = 'lowpass';
      lp.frequency.value = clampedFreq(5200 - 2000 * a);
      lp.Q.value = Math.SQRT1_2;

      const dry = context.createGain();
      dry.gain.value = 1 - 0.22 * a;
      const shaper = context.createWaveShaper();
      shaper.curve = softDriveCurve(1.6 + 1.4 * a);
      shaper.oversample = '4x';
      const wet = context.createGain();
      wet.gain.value = 0.28 * a;
      const sum = context.createGain();

      input.connect(lowShelf);
      lowShelf.connect(lowMid);
      lowMid.connect(lp);
      lp.connect(dry);
      dry.connect(sum);
      lp.connect(shaper);
      shaper.connect(wet);
      wet.connect(sum);
      track(lowShelf, lowMid, lp, dry, shaper, wet, sum);
      return sum;
    }

    if (type === 'chipmunk') {
      const hp = context.createBiquadFilter();
      hp.type = 'highpass';
      hp.frequency.value = clampedFreq(240);
      hp.Q.value = Math.SQRT1_2;

      const pres = context.createBiquadFilter();
      pres.type = 'peaking';
      pres.frequency.value = clampedFreq(2800);
      pres.Q.value = 1.0;
      pres.gain.value = 4.0 * a;

      const shelf = context.createBiquadFilter();
      shelf.type = 'highshelf';
      shelf.frequency.value = clampedFreq(6500);
      shelf.Q.value = 0.7;
      shelf.gain.value = 3.0 * a;

      const makeup = context.createGain();
      makeup.gain.value = 10 ** ((-1.0 * a) / 20);

      input.connect(hp);
      hp.connect(pres);
      pres.connect(shelf);
      shelf.connect(makeup);
      track(hp, pres, shelf, makeup);
      return makeup;
    }

    if (type === 'deep') {
      const lowShelf = context.createBiquadFilter();
      lowShelf.type = 'lowshelf';
      lowShelf.frequency.value = clampedFreq(165);
      lowShelf.Q.value = 0.7;
      lowShelf.gain.value = 4.8 * a;

      const nasalCut = context.createBiquadFilter();
      nasalCut.type = 'peaking';
      nasalCut.frequency.value = clampedFreq(950);
      nasalCut.Q.value = 1.1;
      nasalCut.gain.value = -2.4 * a;

      const pres = context.createBiquadFilter();
      pres.type = 'peaking';
      pres.frequency.value = clampedFreq(3200);
      pres.Q.value = 1.0;
      pres.gain.value = 2.2 * a;

      const dry = context.createGain();
      dry.gain.value = 1 - 0.14 * a;
      const shaper = context.createWaveShaper();
      shaper.curve = asymmetricDriveCurve(1.9);
      shaper.oversample = '4x';
      const dcBlock = context.createBiquadFilter();
      dcBlock.type = 'highpass';
      dcBlock.frequency.value = clampedFreq(35);
      dcBlock.Q.value = Math.SQRT1_2;
      const wet = context.createGain();
      wet.gain.value = 0.18 * a;
      const sum = context.createGain();

      input.connect(lowShelf);
      lowShelf.connect(nasalCut);
      nasalCut.connect(pres);
      pres.connect(dry);
      dry.connect(sum);
      pres.connect(shaper);
      shaper.connect(dcBlock);
      dcBlock.connect(wet);
      wet.connect(sum);
      track(lowShelf, nasalCut, pres, dry, shaper, dcBlock, wet, sum);
      return sum;
    }

    if (type === 'harmony_fifth') {
      const sum = context.createGain();
      const dry = context.createGain();
      dry.gain.value = 1;

      const hp = context.createBiquadFilter();
      hp.type = 'highpass';
      hp.frequency.value = clampedFreq(320);
      hp.Q.value = Math.SQRT1_2;
      const lp = context.createBiquadFilter();
      lp.type = 'lowpass';
      lp.frequency.value = clampedFreq(6500);
      lp.Q.value = Math.SQRT1_2;

      const sheen = context.createBiquadFilter();
      sheen.type = 'highshelf';
      sheen.frequency.value = clampedFreq(4500);
      sheen.Q.value = 0.7;
      sheen.gain.value = 1.8 * a;

      input.connect(dry);
      dry.connect(sum);
      input.connect(hp);
      hp.connect(lp);
      for (const [delaySec, panVal] of [
        [0.011, -0.68],
        [0.019, 0.68],
      ]) {
        const del = context.createDelay(0.1);
        del.delayTime.value = delaySec;
        const g = context.createGain();
        g.gain.value = 0.26 * a;
        const pan = context.createStereoPanner();
        pan.pan.value = panVal;
        lp.connect(del);
        del.connect(g);
        g.connect(pan);
        pan.connect(sum);
        track(del, g, pan);
      }
      sum.connect(sheen);
      track(dry, sum, hp, lp, sheen);
      return sheen;
    }

    if (type === 'telephone') {
      const sum = context.createGain();
      const dry = context.createGain();
      dry.gain.value = 1 - 0.92 * a;
      const wet = context.createGain();
      wet.gain.value = 0.92 * a;

      const hp1 = context.createBiquadFilter();
      hp1.type = 'highpass';
      hp1.frequency.value = clampedFreq(340);
      hp1.Q.value = 0.85;
      const hp2 = context.createBiquadFilter();
      hp2.type = 'highpass';
      hp2.frequency.value = clampedFreq(340);
      hp2.Q.value = 0.85;

      const lp1 = context.createBiquadFilter();
      lp1.type = 'lowpass';
      lp1.frequency.value = clampedFreq(3100);
      lp1.Q.value = 0.85;
      const lp2 = context.createBiquadFilter();
      lp2.type = 'lowpass';
      lp2.frequency.value = clampedFreq(3100);
      lp2.Q.value = 0.85;

      const nasal = context.createBiquadFilter();
      nasal.type = 'peaking';
      nasal.frequency.value = clampedFreq(1450);
      nasal.Q.value = 1.4;
      nasal.gain.value = 5.5;

      // Soft overdrive WaveShaper compresses peaks with 0 ms latency so dry+wet stay phase-aligned.
      const shaper = context.createWaveShaper();
      shaper.curve = softDriveCurve(2.0 + 2.8 * a);
      shaper.oversample = '4x';

      const postHp = context.createBiquadFilter();
      postHp.type = 'highpass';
      postHp.frequency.value = clampedFreq(220);
      postHp.Q.value = Math.SQRT1_2;

      const makeup = context.createGain();
      makeup.gain.value = 1.25;

      input.connect(dry);
      dry.connect(sum);
      input.connect(hp1);
      hp1.connect(hp2);
      hp2.connect(lp1);
      lp1.connect(lp2);
      lp2.connect(nasal);
      nasal.connect(shaper);
      shaper.connect(postHp);
      postHp.connect(makeup);
      makeup.connect(wet);
      wet.connect(sum);
      track(dry, hp1, hp2, lp1, lp2, nasal, shaper, postHp, makeup, wet, sum);
      return sum;
    }

    if (type === 'megaphone') {
      const sum = context.createGain();
      const dry = context.createGain();
      dry.gain.value = 1 - 0.9 * a;
      const wet = context.createGain();
      wet.gain.value = 0.9 * a;

      const hp1 = context.createBiquadFilter();
      hp1.type = 'highpass';
      hp1.frequency.value = clampedFreq(620);
      hp1.Q.value = 0.9;
      const hp2 = context.createBiquadFilter();
      hp2.type = 'highpass';
      hp2.frequency.value = clampedFreq(620);
      hp2.Q.value = 0.9;

      const lp1 = context.createBiquadFilter();
      lp1.type = 'lowpass';
      lp1.frequency.value = clampedFreq(3800);
      lp1.Q.value = 0.9;
      const lp2 = context.createBiquadFilter();
      lp2.type = 'lowpass';
      lp2.frequency.value = clampedFreq(3800);
      lp2.Q.value = 0.9;

      const horn = context.createBiquadFilter();
      horn.type = 'peaking';
      horn.frequency.value = clampedFreq(1950);
      horn.Q.value = 1.6;
      horn.gain.value = 7.5;

      const shaper = context.createWaveShaper();
      shaper.curve = asymmetricDriveCurve(3.5 + 3.5 * a);
      shaper.oversample = '4x';

      const postHp = context.createBiquadFilter();
      postHp.type = 'highpass';
      postHp.frequency.value = clampedFreq(380);
      postHp.Q.value = Math.SQRT1_2;

      const hornSum = context.createGain();
      const del = context.createDelay(0.1);
      del.delayTime.value = 0.011;
      const fb = context.createGain();
      fb.gain.value = 0.24;
      const tap = context.createGain();
      tap.gain.value = 0.35;
      const makeup = context.createGain();
      makeup.gain.value = 1.05;

      input.connect(dry);
      dry.connect(sum);
      input.connect(hp1);
      hp1.connect(hp2);
      hp2.connect(lp1);
      lp1.connect(lp2);
      lp2.connect(horn);
      horn.connect(shaper);
      shaper.connect(postHp);
      postHp.connect(hornSum);
      postHp.connect(del);
      del.connect(fb);
      fb.connect(del);
      del.connect(tap);
      tap.connect(hornSum);
      hornSum.connect(makeup);
      makeup.connect(wet);
      wet.connect(sum);
      track(dry, hp1, hp2, lp1, lp2, horn, shaper, postHp, hornSum, del, fb, tap, makeup, wet, sum);
      return sum;
    }

    if (type === 'vinyl') {
      const sum = context.createGain();
      const dry = context.createGain();
      dry.gain.value = 1 - 0.85 * a;
      const wet = context.createGain();
      wet.gain.value = 0.88 * a;

      const hp = context.createBiquadFilter();
      hp.type = 'highpass';
      hp.frequency.value = clampedFreq(220);
      hp.Q.value = Math.SQRT1_2;

      const lp = context.createBiquadFilter();
      lp.type = 'lowpass';
      lp.frequency.value = clampedFreq(4400);
      lp.Q.value = Math.SQRT1_2;

      const warmMid = context.createBiquadFilter();
      warmMid.type = 'peaking';
      warmMid.frequency.value = clampedFreq(1050);
      warmMid.Q.value = 1.0;
      warmMid.gain.value = 4.2;

      const airCut = context.createBiquadFilter();
      airCut.type = 'highshelf';
      airCut.frequency.value = clampedFreq(3200);
      airCut.Q.value = 0.7;
      airCut.gain.value = -3.5;

      const shaper = context.createWaveShaper();
      shaper.curve = asymmetricDriveCurve(1.8 + 1.2 * a);
      shaper.oversample = '4x';

      const postHp = context.createBiquadFilter();
      postHp.type = 'highpass';
      postHp.frequency.value = clampedFreq(80);
      postHp.Q.value = Math.SQRT1_2;

      const del = context.createDelay(0.05);
      del.delayTime.value = 0.005;
      const lfo = context.createOscillator();
      lfo.type = 'sine';
      lfo.frequency.value = 0.65;
      lfo.start(0);
      oscs.push(lfo);
      const depth = context.createGain();
      depth.gain.value = 0.0011 * a;

      input.connect(dry);
      dry.connect(sum);
      input.connect(hp);
      hp.connect(lp);
      lp.connect(warmMid);
      warmMid.connect(airCut);
      airCut.connect(shaper);
      shaper.connect(postHp);
      postHp.connect(del);
      lfo.connect(depth);
      depth.connect(del.delayTime);
      del.connect(wet);
      wet.connect(sum);
      track(dry, hp, lp, warmMid, airCut, shaper, postHp, del, lfo, depth, wet, sum);
      return sum;
    }

    if (type === 'radio') {
      const sum = context.createGain();
      const dry = context.createGain();
      dry.gain.value = 1 - 0.92 * a;
      const wet = context.createGain();
      wet.gain.value = 0.94 * a;

      const hp1 = context.createBiquadFilter();
      hp1.type = 'highpass';
      hp1.frequency.value = clampedFreq(520);
      hp1.Q.value = 0.9;
      const hp2 = context.createBiquadFilter();
      hp2.type = 'highpass';
      hp2.frequency.value = clampedFreq(520);
      hp2.Q.value = 0.9;

      const lp1 = context.createBiquadFilter();
      lp1.type = 'lowpass';
      lp1.frequency.value = clampedFreq(2600);
      lp1.Q.value = 0.9;
      const lp2 = context.createBiquadFilter();
      lp2.type = 'lowpass';
      lp2.frequency.value = clampedFreq(2600);
      lp2.Q.value = 0.9;

      const nasal = context.createBiquadFilter();
      nasal.type = 'peaking';
      nasal.frequency.value = clampedFreq(1650);
      nasal.Q.value = 1.5;
      nasal.gain.value = 6.0;

      const shaper = context.createWaveShaper();
      shaper.curve = softDriveCurve(2.2 + 2.2 * a);
      shaper.oversample = '4x';

      const postHp = context.createBiquadFilter();
      postHp.type = 'highpass';
      postHp.frequency.value = clampedFreq(300);
      postHp.Q.value = Math.SQRT1_2;

      const amFade = context.createGain();
      amFade.gain.value = 1 - 0.16 * a;
      const lfo = context.createOscillator();
      lfo.type = 'sine';
      lfo.frequency.value = 2.3;
      lfo.start(0);
      oscs.push(lfo);
      const depth = context.createGain();
      depth.gain.value = 0.16 * a;

      const makeup = context.createGain();
      makeup.gain.value = 1.32;

      input.connect(dry);
      dry.connect(sum);
      input.connect(hp1);
      hp1.connect(hp2);
      hp2.connect(lp1);
      lp1.connect(lp2);
      lp2.connect(nasal);
      nasal.connect(shaper);
      shaper.connect(postHp);
      postHp.connect(amFade);
      lfo.connect(depth);
      depth.connect(amFade.gain);
      amFade.connect(makeup);
      makeup.connect(wet);
      wet.connect(sum);
      track(dry, hp1, hp2, lp1, lp2, nasal, shaper, postHp, amFade, lfo, depth, makeup, wet, sum);
      return sum;
    }

    if (type === 'cassette') {
      const sum = context.createGain();
      const dry = context.createGain();
      dry.gain.value = 1 - 0.82 * a;
      const wet = context.createGain();
      wet.gain.value = 0.86 * a;

      const lowShelf = context.createBiquadFilter();
      lowShelf.type = 'lowshelf';
      lowShelf.frequency.value = clampedFreq(180);
      lowShelf.Q.value = 0.7;
      lowShelf.gain.value = 2.8;

      const lp = context.createBiquadFilter();
      lp.type = 'lowpass';
      lp.frequency.value = clampedFreq(5800 - 2200 * a);
      lp.Q.value = 0.65;

      const shaper = context.createWaveShaper();
      shaper.curve = softDriveCurve(1.7 + 1.8 * a);
      shaper.oversample = '4x';

      const del = context.createDelay(0.05);
      del.delayTime.value = 0.006;

      const wowLfo = context.createOscillator();
      wowLfo.type = 'sine';
      wowLfo.frequency.value = 0.9;
      wowLfo.start(0);
      oscs.push(wowLfo);
      const wowDepth = context.createGain();
      wowDepth.gain.value = 0.0009 * a;

      const flutterLfo = context.createOscillator();
      flutterLfo.type = 'sine';
      flutterLfo.frequency.value = 6.2;
      flutterLfo.start(0);
      oscs.push(flutterLfo);
      const flutterDepth = context.createGain();
      flutterDepth.gain.value = 0.00028 * a;

      input.connect(dry);
      dry.connect(sum);
      input.connect(lowShelf);
      lowShelf.connect(lp);
      lp.connect(shaper);
      shaper.connect(del);
      wowLfo.connect(wowDepth);
      wowDepth.connect(del.delayTime);
      flutterLfo.connect(flutterDepth);
      flutterDepth.connect(del.delayTime);
      del.connect(wet);
      wet.connect(sum);
      track(dry, lowShelf, lp, shaper, del, wowLfo, wowDepth, flutterLfo, flutterDepth, wet, sum);
      return sum;
    }

    if (type === 'intercom') {
      const sum = context.createGain();
      const dry = context.createGain();
      dry.gain.value = 1 - 0.88 * a;
      const wet = context.createGain();
      wet.gain.value = 0.9 * a;

      const hp = context.createBiquadFilter();
      hp.type = 'highpass';
      hp.frequency.value = clampedFreq(420);
      hp.Q.value = 0.85;

      const lp = context.createBiquadFilter();
      lp.type = 'lowpass';
      lp.frequency.value = clampedFreq(3900);
      lp.Q.value = 0.85;

      const horn = context.createBiquadFilter();
      horn.type = 'peaking';
      horn.frequency.value = clampedFreq(2100);
      horn.Q.value = 1.4;
      horn.gain.value = 6.5;

      const shaper = context.createWaveShaper();
      shaper.curve = softDriveCurve(2.4 + 1.6 * a);
      shaper.oversample = '4x';

      const paSum = context.createGain();
      const direct = context.createGain();
      direct.gain.value = 0.78;

      input.connect(dry);
      dry.connect(sum);
      input.connect(hp);
      hp.connect(lp);
      lp.connect(horn);
      horn.connect(shaper);
      shaper.connect(direct);
      direct.connect(paSum);
      track(dry, hp, lp, horn, shaper, direct, paSum, wet, sum);

      for (const [delaySec, fbGain, tapGainVal, panVal] of [
        [0.037, 0.38, 0.42, -0.35],
        [0.071, 0.32, 0.34, 0],
        [0.113, 0.26, 0.26, 0.35],
      ]) {
        const del = context.createDelay(0.2);
        del.delayTime.value = delaySec;
        const tapLp = context.createBiquadFilter();
        tapLp.type = 'lowpass';
        tapLp.frequency.value = clampedFreq(3000);
        tapLp.Q.value = Math.SQRT1_2;
        const fb = context.createGain();
        fb.gain.value = fbGain;
        const tapGain = context.createGain();
        tapGain.gain.value = tapGainVal;
        const pan = context.createStereoPanner();
        pan.pan.value = panVal;

        shaper.connect(del);
        del.connect(tapLp);
        tapLp.connect(fb);
        fb.connect(del);
        tapLp.connect(tapGain);
        tapGain.connect(pan);
        pan.connect(paSum);
        track(del, tapLp, fb, tapGain, pan);
      }
      paSum.connect(wet);
      wet.connect(sum);
      return sum;
    }

    if (type === 'robot') {
      const sum = context.createGain();
      const dry = context.createGain();
      dry.gain.value = 1 - 0.72 * a;
      const wet = context.createGain();
      wet.gain.value = 0.88 * a;

      // Ring modulation (74 Hz carrier) gives classic metallic robotic vocoding.
      const ringGain = context.createGain();
      ringGain.gain.value = 0;
      const osc = context.createOscillator();
      osc.type = 'sine';
      osc.frequency.value = 74;
      osc.connect(ringGain.gain);
      osc.start(0);
      oscs.push(osc);

      const bpHp = context.createBiquadFilter();
      bpHp.type = 'highpass';
      bpHp.frequency.value = clampedFreq(320);
      bpHp.Q.value = 0.8;
      const bpLp = context.createBiquadFilter();
      bpLp.type = 'lowpass';
      bpLp.frequency.value = clampedFreq(5200);
      bpLp.Q.value = 0.8;

      const combSum = context.createGain();
      input.connect(ringGain);
      ringGain.connect(bpHp);
      bpHp.connect(bpLp);
      bpLp.connect(combSum);

      for (const delaySec of [0.0073, 0.0111]) {
        const del = context.createDelay(0.1);
        del.delayTime.value = delaySec;
        const fb = context.createGain();
        fb.gain.value = 0.42;
        const tap = context.createGain();
        tap.gain.value = 0.38;
        bpLp.connect(del);
        del.connect(fb);
        fb.connect(del);
        del.connect(tap);
        tap.connect(combSum);
        track(del, fb, tap);
      }

      const limiter = context.createWaveShaper();
      limiter.curve = softDriveCurve(1.5);
      limiter.oversample = '4x';

      input.connect(dry);
      dry.connect(sum);
      combSum.connect(limiter);
      limiter.connect(wet);
      wet.connect(sum);
      track(dry, ringGain, osc, bpHp, bpLp, combSum, limiter, wet, sum);
      return sum;
    }

    if (type === 'bitcrusher') {
      // Digital decimation happens on raw PCM in repairChannels(); polish upper aliasing cleanly.
      const lp = context.createBiquadFilter();
      lp.type = 'lowpass';
      lp.frequency.value = clampedFreq(9500 - 2500 * a);
      lp.Q.value = Math.SQRT1_2;

      const pres = context.createBiquadFilter();
      pres.type = 'peaking';
      pres.frequency.value = clampedFreq(2400);
      pres.Q.value = 1.1;
      pres.gain.value = 2.5 * a;

      input.connect(lp);
      lp.connect(pres);
      track(lp, pres);
      return pres;
    }

    if (type === 'overdrive') {
      const sum = context.createGain();
      const dry = context.createGain();
      dry.gain.value = 1 - 0.72 * a;
      const wet = context.createGain();
      wet.gain.value = 0.82 * a;

      const hp = context.createBiquadFilter();
      hp.type = 'highpass';
      hp.frequency.value = clampedFreq(240);
      hp.Q.value = Math.SQRT1_2;

      const preMid = context.createBiquadFilter();
      preMid.type = 'peaking';
      preMid.frequency.value = clampedFreq(1600);
      preMid.Q.value = 0.9;
      preMid.gain.value = 4.5;

      const shaper = context.createWaveShaper();
      shaper.curve = asymmetricDriveCurve(4.0 + 5.5 * a);
      shaper.oversample = '4x';

      const postHp = context.createBiquadFilter();
      postHp.type = 'highpass';
      postHp.frequency.value = clampedFreq(80);
      postHp.Q.value = Math.SQRT1_2;

      const lp = context.createBiquadFilter();
      lp.type = 'lowpass';
      lp.frequency.value = clampedFreq(5400);
      lp.Q.value = Math.SQRT1_2;

      const bite = context.createBiquadFilter();
      bite.type = 'peaking';
      bite.frequency.value = clampedFreq(2800);
      bite.Q.value = 1.1;
      bite.gain.value = 2.8;

      const makeup = context.createGain();
      makeup.gain.value = 0.85;

      input.connect(dry);
      dry.connect(sum);
      input.connect(hp);
      hp.connect(preMid);
      preMid.connect(shaper);
      shaper.connect(postHp);
      postHp.connect(lp);
      lp.connect(bite);
      bite.connect(makeup);
      makeup.connect(wet);
      wet.connect(sum);
      track(dry, hp, preMid, shaper, postHp, lp, bite, makeup, wet, sum);
      return sum;
    }

    if (type === 'tremolo') {
      const tremGain = context.createGain();
      tremGain.gain.value = 1 - 0.46 * a;

      const ampLfo = context.createOscillator();
      ampLfo.type = 'sine';
      ampLfo.frequency.value = 6.0;
      ampLfo.start(0);
      oscs.push(ampLfo);
      const ampDepth = context.createGain();
      ampDepth.gain.value = 0.46 * a;

      const shelf = context.createBiquadFilter();
      shelf.type = 'highshelf';
      shelf.frequency.value = clampedFreq(6000);
      shelf.Q.value = 0.7;
      shelf.gain.value = 2.5 * a;

      const pan = context.createStereoPanner();
      pan.pan.value = 0;

      const panLfo = context.createOscillator();
      panLfo.type = 'sine';
      panLfo.frequency.value = 3.0;
      panLfo.start(0);
      oscs.push(panLfo);
      const panDepth = context.createGain();
      panDepth.gain.value = 0.38 * a;

      input.connect(tremGain);
      ampLfo.connect(ampDepth);
      ampDepth.connect(tremGain.gain);
      tremGain.connect(shelf);
      shelf.connect(pan);
      panLfo.connect(panDepth);
      panDepth.connect(pan.pan);
      track(tremGain, ampLfo, ampDepth, shelf, pan, panLfo, panDepth);
      return pan;
    }

    if (type === 'whisper') {
      const sum = context.createGain();
      const dry = context.createGain();
      dry.gain.value = 1 - 0.82 * a;
      const wet = context.createGain();
      wet.gain.value = 0.92 * a;

      const hp1 = context.createBiquadFilter();
      hp1.type = 'highpass';
      hp1.frequency.value = clampedFreq(650);
      hp1.Q.value = 0.85;
      const hp2 = context.createBiquadFilter();
      hp2.type = 'highpass';
      hp2.frequency.value = clampedFreq(650);
      hp2.Q.value = 0.85;

      const thinBody = context.createBiquadFilter();
      thinBody.type = 'peaking';
      thinBody.frequency.value = clampedFreq(320);
      thinBody.Q.value = 1.0;
      thinBody.gain.value = -6.0;

      const breathPresence = context.createBiquadFilter();
      breathPresence.type = 'peaking';
      breathPresence.frequency.value = clampedFreq(3800);
      breathPresence.Q.value = 0.8;
      breathPresence.gain.value = 4.5;

      const air = context.createBiquadFilter();
      air.type = 'highshelf';
      air.frequency.value = clampedFreq(6500);
      air.Q.value = 0.7;
      air.gain.value = 6.5;

      const shaper = context.createWaveShaper();
      shaper.curve = softDriveCurve(1.8);
      shaper.oversample = '4x';

      const wSum = context.createGain();
      const direct = context.createGain();
      direct.gain.value = 0.55;

      input.connect(dry);
      dry.connect(sum);
      input.connect(hp1);
      hp1.connect(hp2);
      hp2.connect(thinBody);
      thinBody.connect(breathPresence);
      breathPresence.connect(air);
      air.connect(shaper);
      shaper.connect(direct);
      direct.connect(wSum);
      track(dry, hp1, hp2, thinBody, breathPresence, air, shaper, direct, wSum, wet, sum);

      for (const [delaySec, panVal] of [
        [0.013, -0.85],
        [0.023, 0.85],
      ]) {
        const del = context.createDelay(0.1);
        del.delayTime.value = delaySec;
        const fb = context.createGain();
        fb.gain.value = 0.18;
        const tapGain = context.createGain();
        tapGain.gain.value = 0.5;
        const pan = context.createStereoPanner();
        pan.pan.value = panVal;
        shaper.connect(del);
        del.connect(fb);
        fb.connect(del);
        del.connect(tapGain);
        tapGain.connect(pan);
        pan.connect(wSum);
        track(del, fb, tapGain, pan);
      }
      wSum.connect(wet);
      wet.connect(sum);
      return sum;
    }

    if (type === 'space') {
      const sum = context.createGain();
      const dry = context.createGain();
      dry.gain.value = 1 - 0.35 * a;
      const wet = context.createGain();
      wet.gain.value = 0.72 * a;

      const hp = context.createBiquadFilter();
      hp.type = 'highpass';
      hp.frequency.value = clampedFreq(220);
      hp.Q.value = Math.SQRT1_2;

      const lfo = context.createOscillator();
      lfo.type = 'sine';
      lfo.frequency.value = 0.28;
      lfo.start(0);
      oscs.push(lfo);

      input.connect(dry);
      dry.connect(sum);
      input.connect(hp);
      track(dry, wet, hp, lfo, sum);

      for (const [baseDelay, depthSign, panVal] of [
        [0.0065, 1, -0.78],
        [0.0078, -1, 0.78],
      ]) {
        const del = context.createDelay(0.1);
        del.delayTime.value = baseDelay;
        const depth = context.createGain();
        depth.gain.value = depthSign * 0.0036 * a;
        const fb = context.createGain();
        fb.gain.value = 0.45 * a;
        const pan = context.createStereoPanner();
        pan.pan.value = panVal;

        lfo.connect(depth);
        depth.connect(del.delayTime);
        hp.connect(del);
        del.connect(fb);
        fb.connect(del);
        del.connect(pan);
        pan.connect(wet);
        track(del, depth, fb, pan);
      }
      wet.connect(sum);
      return sum;
    }

    if (type === 'angel') {
      const mudTrim = context.createBiquadFilter();
      mudTrim.type = 'peaking';
      mudTrim.frequency.value = clampedFreq(260);
      mudTrim.Q.value = 1.0;
      mudTrim.gain.value = -1.8 * a;

      const air = context.createBiquadFilter();
      air.type = 'highshelf';
      air.frequency.value = clampedFreq(7500);
      air.Q.value = 0.7;
      air.gain.value = 4.2 * a;

      const sum = context.createGain();
      const dry = context.createGain();
      dry.gain.value = 1;

      const haloHp = context.createBiquadFilter();
      haloHp.type = 'highpass';
      haloHp.frequency.value = clampedFreq(450);
      haloHp.Q.value = Math.SQRT1_2;

      const haloGain = context.createGain();
      haloGain.gain.value = 0.32 * a;

      const lfo = context.createOscillator();
      lfo.type = 'sine';
      lfo.frequency.value = 0.38;
      lfo.start(0);
      oscs.push(lfo);

      input.connect(mudTrim);
      mudTrim.connect(air);
      air.connect(dry);
      dry.connect(sum);
      air.connect(haloHp);
      track(mudTrim, air, sum, dry, haloHp, haloGain, lfo);

      for (const [baseDelay, depthSign, panVal] of [
        [0.015, 1, -0.8],
        [0.022, -1, 0.8],
      ]) {
        const del = context.createDelay(0.1);
        del.delayTime.value = baseDelay;
        const depth = context.createGain();
        depth.gain.value = depthSign * 0.0018 * a;
        const pan = context.createStereoPanner();
        pan.pan.value = panVal;

        lfo.connect(depth);
        depth.connect(del.delayTime);
        haloHp.connect(del);
        del.connect(pan);
        pan.connect(haloGain);
        track(del, depth, pan);
      }
      haloGain.connect(sum);
      return sum;
    }

    if (type === 'underwater') {
      const sum = context.createGain();
      const dry = context.createGain();
      dry.gain.value = 1 - 0.92 * a;
      const wet = context.createGain();
      wet.gain.value = 0.96 * a;

      const thump = context.createBiquadFilter();
      thump.type = 'peaking';
      thump.frequency.value = clampedFreq(190);
      thump.Q.value = 1.0;
      thump.gain.value = 3.5;

      const lp1 = context.createBiquadFilter();
      lp1.type = 'lowpass';
      lp1.frequency.value = clampedFreq(620 - 180 * a);
      lp1.Q.value = 2.2;

      const lfo = context.createOscillator();
      lfo.type = 'sine';
      lfo.frequency.value = 0.42;
      lfo.start(0);
      oscs.push(lfo);
      const depth = context.createGain();
      depth.gain.value = 220 * a;

      const lp2 = context.createBiquadFilter();
      lp2.type = 'lowpass';
      lp2.frequency.value = clampedFreq(780 - 180 * a);
      lp2.Q.value = 1.1;

      const uSum = context.createGain();
      const direct = context.createGain();
      direct.gain.value = 0.8;
      const makeup = context.createGain();
      makeup.gain.value = 1.38;

      input.connect(dry);
      dry.connect(sum);
      input.connect(thump);
      thump.connect(lp1);
      lfo.connect(depth);
      depth.connect(lp1.frequency);
      lp1.connect(lp2);
      lp2.connect(direct);
      direct.connect(uSum);
      track(dry, thump, lp1, lfo, depth, lp2, uSum, direct, makeup, wet, sum);

      for (const [delaySec, panVal] of [
        [0.011, -0.45],
        [0.017, 0.45],
      ]) {
        const del = context.createDelay(0.1);
        del.delayTime.value = delaySec;
        const g = context.createGain();
        g.gain.value = 0.3 * a;
        const pan = context.createStereoPanner();
        pan.pan.value = panVal;
        lp2.connect(del);
        del.connect(g);
        g.connect(pan);
        pan.connect(uSum);
        track(del, g, pan);
      }
      uSum.connect(makeup);
      makeup.connect(wet);
      wet.connect(sum);
      return sum;
    }

    if (type === 'autopan') {
      const sum = context.createGain();
      const lfo = context.createOscillator();
      lfo.type = 'sine';
      lfo.frequency.value = 0.24;
      lfo.start(0);
      oscs.push(lfo);

      const mainPan = context.createStereoPanner();
      mainPan.pan.value = 0;
      const mainDepth = context.createGain();
      mainDepth.gain.value = 0.92 * a;

      const refDelay = context.createDelay(0.05);
      refDelay.delayTime.value = 0.018;
      const refLp = context.createBiquadFilter();
      refLp.type = 'lowpass';
      refLp.frequency.value = clampedFreq(4200);
      refLp.Q.value = Math.SQRT1_2;
      const refGain = context.createGain();
      refGain.gain.value = 0.18 * a;
      const refPan = context.createStereoPanner();
      refPan.pan.value = 0;
      const refDepth = context.createGain();
      refDepth.gain.value = -0.65 * a;

      input.connect(mainPan);
      lfo.connect(mainDepth);
      mainDepth.connect(mainPan.pan);
      mainPan.connect(sum);

      input.connect(refDelay);
      refDelay.connect(refLp);
      refLp.connect(refGain);
      refGain.connect(refPan);
      lfo.connect(refDepth);
      refDepth.connect(refPan.pan);
      refPan.connect(sum);

      track(sum, lfo, mainPan, mainDepth, refDelay, refLp, refGain, refPan, refDepth);
      return sum;
    }

    // ---- [2026-12-10] Claude: ten more. No DynamicsCompressorNode (0 ms lookahead); the dry voice is never
    // delayed; echoes and rooms are DelayNode feedback loops (each loop holds a DelayNode, as Web Audio needs).
    // Web Audio reads a low/high-pass Q in dB: 0 dB is already a resonant peak (about +1.2 dB), which made the
    // long comb loops below grow instead of fade. -3.01 dB is the flat Butterworth shape; it is the default here.
    const biquad = (kind, freq, q = kind === 'lowpass' || kind === 'highpass' ? -3.01 : Math.SQRT1_2, gainDb = 0) => {
      const f = context.createBiquadFilter();
      f.type = kind;
      f.frequency.value = clampedFreq(freq);
      f.Q.value = q;
      f.gain.value = gainDb;
      return track(f);
    };
    const level = v => {
      const g = context.createGain();
      g.gain.value = v;
      return track(g);
    };
    const pan = v => {
      const p = context.createStereoPanner();
      p.pan.value = v;
      return track(p);
    };
    const delay = (sec, max = 1) => {
      const d = context.createDelay(max);
      d.delayTime.value = sec;
      return track(d);
    };
    const lfo = (hz, kind = 'sine') => {
      const o = context.createOscillator();
      o.type = kind;
      o.frequency.value = hz;
      o.start(0);
      oscs.push(o);
      return track(o);
    };
    const shaper = curve => {
      const w = context.createWaveShaper();
      w.curve = curve;
      w.oversample = '4x';
      return track(w);
    };
    const chain = (...stages) => {
      for (let i = 1; i < stages.length; i++) stages[i - 1].connect(stages[i]);
      return stages[stages.length - 1];
    };
    // A dry path plus a wet bus; returns [sum, wetBus].
    const dryWet = (dryLevel, wetLevel) => {
      const sum = level(1);
      const dry = level(dryLevel);
      const wet = level(wetLevel);
      input.connect(dry);
      dry.connect(sum);
      wet.connect(sum);
      return [sum, wet];
    };
    // A feedback echo: from -> delay -> (filters) -> out, and back into the delay at `feedback`.
    const echoLoop = (from, sec, feedback, loHz, hiHz, out, gainTo = 1, panTo = 0) => {
      const d = delay(sec, 2);
      const hp = biquad('highpass', loHz);
      const lp = biquad('lowpass', hiHz);
      const fb = level(feedback);
      const send = level(gainTo);
      const p = pan(panTo);
      from.connect(d);
      chain(d, hp, lp);
      lp.connect(fb);
      fb.connect(d);
      chain(lp, send, p, out);
    };
    // A small room: parallel comb filters (feedback delays, darkened in the loop), spread left and right,
    // then two all-pass stages to smear the comb ringing.
    const combRoom = (from, delaysMs, feedback, darkHz, out, gainTo = 1) => {
      const bus = level(gainTo / delaysMs.length * 2.2);
      delaysMs.forEach((ms, i) => {
        const d = delay(ms / 1000, 0.2);
        const lp = biquad('lowpass', darkHz);
        const fb = level(feedback);
        const p = pan(i % 2 ? 0.55 : -0.55);
        from.connect(d);
        chain(d, lp, fb, d);
        chain(lp, p, bus);
      });
      chain(bus, biquad('allpass', 700, 0.6), biquad('allpass', 2300, 0.6), out);
    };

    if (type === 'toy') {
      const [sum, wet] = dryWet(1 - 0.92 * a, 0.92 * a);
      const body = chain(input, biquad('highpass', 900, 0.9), biquad('highpass', 900, 0.9),
        biquad('lowpass', 4200, 0.9), biquad('lowpass', 4200, 0.9), biquad('peaking', 2300, 1.8, 8));
      // plastic shell: a 1.1 ms copy added back (comb notches), then the tiny speaker breaking up
      const shell = level(0.45);
      const shellSum = level(1);
      body.connect(shellSum);
      chain(body, delay(0.0011, 0.01), shell, shellSum);
      chain(shellSum, shaper(softDriveCurve(2.4 + 1.6 * a)), biquad('highpass', 500), level(0.85), wet);
      return sum;
    }

    if (type === 'walkie') {
      // band and grit here; the hiss and the squelch at the end of each line come from the PCM pass
      const [sum, wet] = dryWet(1 - 0.92 * a, 0.92 * a);
      chain(input, biquad('highpass', 450, 0.9), biquad('highpass', 450, 0.9), biquad('lowpass', 2900, 0.9),
        biquad('lowpass', 2900, 0.9), biquad('peaking', 1800, 1.4, 5), shaper(asymmetricDriveCurve(3 + 3 * a)),
        biquad('highpass', 300), level(0.75), wet);
      return sum;
    }

    if (type === 'ktv') {
      const [sum, wet] = dryWet(1, 0.55 * a);
      const pres = chain(input, biquad('peaking', 3000, 0.9, 1.5 * a));
      // the karaoke echo: about 140 ms, each repeat darker; two taps a little apart for width
      echoLoop(pres, 0.14, 0.42, 280, 3400, wet, 1, -0.35);
      echoLoop(pres, 0.152, 0.4, 280, 3200, wet, 0.85, 0.35);
      combRoom(pres, [23, 29, 37], 0.5, 4200, wet, 0.45);
      return sum;
    }

    if (type === 'bathroom') {
      const [sum, wet] = dryWet(1 - 0.15 * a, 0.5 * a);
      const box = chain(input, biquad('peaking', 420, 1.1, 3.5 * a));
      combRoom(box, [7.7, 9.1, 11.3, 13.9, 16.1, 18.7], 0.78, 9000, wet, 1);
      // the voice itself a little boxy too
      const boxy = level(0.25 * a);
      chain(box, boxy, sum);
      return sum;
    }

    if (type === 'stadium') {
      const [sum, wet] = dryWet(1 - 0.1 * a, 0.6 * a);
      // the stands answer late and far: two big echoes, left and right
      for (const [sec, g, p] of [[0.23, 0.55, -0.55], [0.47, 0.35, 0.55]]) {
        chain(input, delay(sec, 1), biquad('highpass', 250), biquad('lowpass', 2200), level(g), pan(p), wet);
      }
      const pre = chain(input, delay(0.06, 0.2));
      combRoom(pre, [41, 47, 53, 61], 0.86, 3500, wet, 0.6);
      return sum;
    }

    if (type === 'cave') {
      // the voice a little deeper (low shelf, no delay), under a dark, long rock-wall tail and an echo
      const sum = level(1);
      const wet = level(0.62 * a);
      chain(input, biquad('lowshelf', 160, 0.7, 3 * a), level(1 - 0.2 * a), sum);
      combRoom(input, [59, 67, 73, 83, 97], 0.88, 1500, wet, 1);
      echoLoop(input, 0.19, 0.3, 150, 1200, wet, 0.5, 0);
      wet.connect(sum);
      return sum;
    }

    if (type === 'slapback') {
      const [sum, wet] = dryWet(1, 0.5 * a);
      const tape = chain(input, delay(0.105, 0.5), biquad('highpass', 350), biquad('lowpass', 4000),
        shaper(softDriveCurve(1.5)));
      const fb = level(0.12);
      // one short repeat, a faint second one through the loop
      const back = delay(0.105, 0.5);
      chain(tape, fb, back, tape);
      tape.connect(wet);
      return sum;
    }

    if (type === 'choir') {
      const [sum, wet] = dryWet(1 - 0.1 * a, 0.38 * a);
      const voices = chain(input, biquad('highpass', 200), biquad('lowpass', 7000));
      for (const [ms, hz, p] of [[18, 0.31, -0.8], [24, 0.43, 0.3], [29, 0.57, -0.3], [35, 0.71, 0.8]]) {
        const d = delay(ms / 1000, 0.1);
        const depth = level(0.0025);
        chain(lfo(hz), depth, d.delayTime);
        chain(voices, d, pan(p), wet);
      }
      return sum;
    }

    if (type === 'phaser') {
      const m = 1 + 0.5 * a;              // the notches take some loudness away; this gives it back
      const [sum, wet] = dryWet((1 - 0.45 * a) * m, 0.5 * a * m);
      const sweep = lfo(0.4);
      let node = input;
      for (const base of [300, 520, 900, 1500, 2600, 4200]) {
        const ap = biquad('allpass', base, 0.7);
        const depth = level(base * 0.6 * a);
        chain(sweep, depth, ap.frequency);
        node.connect(ap);
        node = ap;
      }
      node.connect(wet);
      return sum;
    }

    if (type === 'autowah') {
      const [sum, wet] = dryWet(1 - 0.6 * a, 1.9 * a);
      // envelope: |x| smoothed to about 8 Hz, opening the band-pass from 350 Hz upward as the voice gets louder
      const rect = shaper(Float32Array.from({ length: 2049 }, (_, i) => Math.abs(i / 1024 - 1)));
      const env = chain(input, rect, biquad('lowpass', 8, 0.5), biquad('lowpass', 8, 0.5));
      const band = biquad('bandpass', 350, 3.5);
      chain(env, level(7000 * a), band.frequency);
      chain(input, band, wet);
      return sum;
    }

    return input;
  }

  const globalFx = normalizeSpecialFx(recipe?.specialFx);
  const overrideRegions = (recipe?.effectRegions ?? []).filter(
    r => r.specialFx && r.specialFx !== 'inherit',
  );

  if (!overrideRegions.length) {
    const out = buildBranch(source, globalFx.type, globalFx.amount);
    return {
      output: out,
      disconnect() {
        for (const osc of oscs) {
          try { osc.stop(); } catch {}
        }
        for (const n of nodes) n.disconnect();
      },
    };
  }

  const sum = context.createGain();
  nodes.push(sum);

  function send(region) {
    const gain = context.createGain();
    const activeOutside = !region && !overrideRegions.some(r => timeOffset >= r.start && timeOffset < r.end);
    const activeInside = region && timeOffset >= region.start && timeOffset < region.end;
    gain.gain.setValueAtTime((region ? activeInside : activeOutside) ? 1 : 0, 0);
    source.connect(gain);
    nodes.push(gain);
    for (const r of region ? [region] : overrideRegions) {
      if (r.end <= timeOffset || r.start >= endLimit) continue;
      const fade = Math.min(0.015, (r.end - r.start) / 3);
      const inside = region ? 1 : 0;
      const outside = 1 - inside;
      const rs = r.start - timeOffset;
      const re = r.end - timeOffset;
      if (rs >= 0) {
        gain.gain.setValueAtTime(outside, rs);
        gain.gain.linearRampToValueAtTime(inside, rs + fade);
      }
      if (r.end < endLimit) {
        gain.gain.setValueAtTime(inside, Math.max(0, re - fade));
        gain.gain.linearRampToValueAtTime(outside, re);
      }
    }
    return gain;
  }

  if (globalFx.type !== 'off' && globalFx.amount > 0) {
    const out = buildBranch(send(), globalFx.type, globalFx.amount);
    out.connect(sum);
  } else {
    send().connect(sum);
  }

  for (const r of overrideRegions) {
    const rType = r.specialFx;
    const rAmt = rType === 'off' ? 0 : r.specialFxAmount ?? 75;
    if (rType === 'off' || rAmt <= 0) {
      send(r).connect(sum);
    } else {
      const out = buildBranch(send(r), rType, rAmt);
      out.connect(sum);
    }
  }

  return {
    output: sum,
    disconnect() {
      for (const osc of oscs) {
        try { osc.stop(); } catch {}
      }
      for (const n of nodes) n.disconnect();
    },
  };
}
