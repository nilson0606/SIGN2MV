// Editing starting points, never effects applied during capture or archive migration.
// Still written with each capture; it no longer selects a starting point (see initialRecordingEffects).
export const recordingSceneDefaultsVersion='hall-echo-v1';
const sceneFilenameLabels={intimate:'貼近耳邊',acoustic:'木吉他',hall:'大廳一般流行',pop:'明亮流行',ballad:'大廳慢板抒情',sacred:'教堂',concert:'演唱會舞台',dream:'夢幻',custom:'自訂'};
export function recordingSceneSuffix(meta){
  // Only explicitly saved new metadata opts in; old names are never inferred retroactively.
  // 'none' (no reverb, no echo) is deliberately absent: a dry copy gets no scene in its name.
  const saved=meta.postScene;
  return saved?.version===1&&Object.hasOwn(sceneFilenameLabels,saved.id)?`情境_${sceneFilenameLabels[saved.id]}`:'';
}
const echo=(amount=0,timeMs=300,repeats=3,feedback=40,pingPong=false)=>({amount,timeMs,repeats,feedback,pingPong});
const scene=(label,space,reverb,decay,preDelayMs,brightness,width,delay=echo())=>({label,effects:{reverb,reverbOptions:{space,decay,preDelayMs},reverbTone:{brightness,width},echo:delay}});
export const recordingScenes={
  // The default: reverb and echo off. The hall shape stays so raising the slider gives the hall sound.
  none:scene('不加殘響與回聲（預設）','hall',0,1.8,25,0,100),
  intimate:scene('錄音室 · 貼近乾爽','studio',12,.4,8,-5,65),
  acoustic:scene('房間 · 自然木吉他','room',16,.6,12,0,80),
  pop:scene('板式 · 明亮流行（推薦）','plate',20,1.2,20,12,95,echo(8,320,2,35,false)),
  hall:scene('大廳 · 溫暖抒情','hall',24,2.0,28,-8,100,echo(10,360,2,35,true)),
  sacred:scene('教堂 · 莊嚴長尾','church',26,4.2,55,-15,100),
  dream:scene('夢幻 · 空靈回聲','dream',30,3.6,75,5,100,echo(12,520,3,30,true)),
};
export function defaultRecordingEffects(){return structuredClone(recordingScenes.none.effects);}
export function initialRecordingEffects(row){
  // Saved settings win; every recording without them, new or old, starts dry.
  return row?.vocalEffects?structuredClone(row.vocalEffects):defaultRecordingEffects();
}
export function matchingRecordingScene(value){
  return Object.entries(recordingScenes).find(([,s])=>{
    const p=s.effects;
    return value.reverb===p.reverb
      &&['space','decay','preDelayMs'].every(k=>value.reverbOptions?.[k]===p.reverbOptions[k])
      &&(value.reverbTone?.brightness??0)===p.reverbTone.brightness
      &&(value.reverbTone?.width??100)===p.reverbTone.width
      &&Object.entries(p.echo).every(([k,v])=>(value.echo?.[k]??echo()[k])===v);
  })?.[0]??'';
}

// Curated tonal presets with clearly audible separation; legacy emotion names stay supported in saved files.
const emotion=(label,help,low,mid,high,compression='off',softening='off')=>({label,help,eq:{low,mid,high},compression,softening});
export const recordingEmotions={
  original:emotion('原音','不額外調整音色：EQ 歸零與壓縮關閉；其餘效果保留。',0,0,0),
  warm:emotion('溫暖厚實','加強低頻厚度並輕度穩住人聲，減緩單薄與刺耳感。',3,0,-2,'light'),
  bright:emotion('清新明亮','提升清晰度與高頻空氣透亮，讓聲音從伴奏裡浮出來。',-1,2,3,'light'),
  pop:emotion('流行突出（推薦）','增強存在感並中度穩定大小聲，最接近商發流行人聲比例。',1,3,2,'medium'),
  dreamy:emotion('夢幻柔和','柔和收斂中高頻銳度，搭配夢幻／大廳殘響特別耐聽。',0,-2,-3,'light','light'),
  live:emotion('現場強烈','強穩壓縮與咬字亮度，副歌飆高音不破音、小聲字句也清楚。',2,3,2,'strong'),
};
const legacyEmotionLabels={
  intimate:'溫柔親密',sweet:'甜蜜幸福',sincere:'深情真摯',nostalgic:'思念懷舊',
  lonely:'孤單落寞',fragile:'悲傷脆弱',calm:'釋懷平靜',resolute:'堅定振奮',passionate:'激昂奔放',
};
export function matchingRecordingEmotion({effects={},softening='off'}={}){
  return Object.entries(recordingEmotions).find(([,p])=>p.softening===softening
    &&p.compression===(effects.compression??'off')
    &&['low','mid','high'].every(k=>p.eq[k]===(effects.eq?.[k]??0)))?.[0]??'custom';
}
export function recordingEmotionLabel(settings){
  const id=matchingRecordingEmotion(settings);
  return recordingEmotions[id]?.label??legacyEmotionLabels[id]??'自訂音色';
}
export function recordingEmotionSuffix(meta){
  const saved=meta.postEmotion;
  if(saved?.version!==1||saved.id==='original')return '';
  const label=saved.id==='custom'?'自訂音色':(recordingEmotions[saved.id]?.label??legacyEmotionLabels[saved.id]);
  return label?`情緒_${label}`:'';
}

// One-click complete studio chains built from real tested DSP modules.
export const studioMasterPresets={
  original:{
    label:'原音還原（全部關閉）',
    help:'關閉所有清理、低切、空氣感、加厚、讓位、EQ、壓縮、殘響與響度標準化，回到乾淨原始收音。',
    effects:{
      hpfHz:0,cleanup:{noise:0,deess:0,deessHz:6000,breath:0},
      pitchCorrection:{amount:0,target:'chromatic',speedMs:120,preserveVibrato:true},
      eq:{low:0,mid:0,high:0},air:0,compression:'off',doubler:0,ducking:0,
      reverb:0,reverbOptions:{space:'hall',decay:1.8,preDelayMs:25},reverbTone:{brightness:0,width:100},
      echo:echo(),normalize:false,
    },
    softening:'off',
  },
  studio_pop:{
    label:'✨ 錄音室清晰流行（推薦）',
    help:'90 Hz 低切＋有效去噪與齒音＋中度穩態壓縮＋高頻空氣感＋伴奏微讓位＋板式殘響與響度標準化，一鍵最有感。',
    effects:{
      hpfHz:90,cleanup:{noise:35,deess:35,deessHz:6000,breath:25},
      pitchCorrection:{amount:0,target:'chromatic',speedMs:120,preserveVibrato:true},
      eq:{low:1,mid:2,high:2},air:40,compression:'medium',doubler:15,ducking:35,
      reverb:18,reverbOptions:{space:'plate',decay:1.2,preDelayMs:18},reverbTone:{brightness:10,width:95},
      echo:echo(8,320,2,35,false),normalize:true,
    },
    softening:'off',
  },
  studio_pop_dry:{
    label:'🎙️ 錄音室清晰乾爽（低殘響／微回聲）',
    help:'沿用「錄音室清晰流行」的人聲清理、低切、空氣感、中度壓縮、伴奏讓位與響度標準化，但把殘響收斂至 9%／0.7 秒、回聲降至 3%（1 次），聽起來更貼耳乾爽。',
    effects:{
      hpfHz:90,cleanup:{noise:35,deess:35,deessHz:6000,breath:25},
      pitchCorrection:{amount:0,target:'chromatic',speedMs:120,preserveVibrato:true},
      eq:{low:1,mid:2,high:2},air:40,compression:'medium',doubler:10,ducking:35,
      reverb:9,reverbOptions:{space:'plate',decay:.7,preDelayMs:14},reverbTone:{brightness:6,width:85},
      echo:echo(3,300,1,30,false),normalize:true,
    },
    softening:'off',
  },
  // [Claude 2026-12-05] 錄起來偏悶的聲音：量過他的錄音，原始比原唱人聲 2 kHz 以上暗 4～8 dB，「清晰乾爽」補回一半。
  // 齒音 35% 會再削掉約 3 dB 高頻，所以這組齒音只輕抑制 15%、高頻 +4、空氣感 60%、不加厚；量出來 5 kHz 以上跟原唱差不多亮（3.5～5 kHz 還少約 2.5 dB）。
  studio_bright:{
    label:'🔆 錄音室清亮（錄音偏悶時）',
    help:'沿用「錄音室清晰乾爽」的低切、去噪、中度壓縮、伴奏讓位、短殘響與響度標準化，但齒音只輕抑制 15%、高頻 +4 dB、空氣感 60%、不加厚、殘響更明亮，適合錄起來偏悶的聲音。',
    effects:{
      hpfHz:90,cleanup:{noise:35,deess:15,deessHz:6000,breath:25},
      pitchCorrection:{amount:0,target:'chromatic',speedMs:120,preserveVibrato:true},
      eq:{low:0,mid:2,high:4},air:60,compression:'medium',doubler:0,ducking:35,
      reverb:9,reverbOptions:{space:'plate',decay:.7,preDelayMs:14},reverbTone:{brightness:15,width:85},
      echo:echo(3,300,1,30,false),normalize:true,
    },
    softening:'off',
  },
  warm_ballad:{
    label:'🌙 溫暖抒情大廳',
    help:'80 Hz 低切＋低頻微增厚＋輕度溫潤壓縮＋250 Hz 潔淨大廳長尾＋左右細微回聲＋伴奏讓位，適合慢歌翻唱。',
    effects:{
      hpfHz:80,cleanup:{noise:35,deess:30,deessHz:6000,breath:20},
      pitchCorrection:{amount:0,target:'chromatic',speedMs:120,preserveVibrato:true},
      eq:{low:2,mid:1,high:0},air:25,compression:'light',doubler:10,ducking:40,
      reverb:24,reverbOptions:{space:'hall',decay:2.0,preDelayMs:28},reverbTone:{brightness:-8,width:100},
      echo:echo(10,360,2,35,true),normalize:true,
    },
    softening:'off',
  },
  wide_chorus:{
    label:'🎤 副歌寬廣立體',
    help:'100 Hz 低切＋強穩壓縮＋雙軌立體加厚＋高空氣感＋伴奏讓位，副歌與高音段落特別飽滿開闊。',
    effects:{
      hpfHz:100,cleanup:{noise:35,deess:40,deessHz:6000,breath:30},
      pitchCorrection:{amount:0,target:'chromatic',speedMs:120,preserveVibrato:true},
      eq:{low:0,mid:3,high:2},air:45,compression:'strong',doubler:40,ducking:45,
      reverb:22,reverbOptions:{space:'hall',decay:2.2,preDelayMs:30},reverbTone:{brightness:5,width:100},
      echo:echo(12,350,3,35,true),normalize:true,
    },
    softening:'off',
  },
  intimate_clean:{
    label:'🎧 貼近清唱自然',
    help:'保留最大自然動態與原音色，只做 80 Hz 低切、輕微清理底噪與短尾錄音室空間，不加多餘修飾。',
    effects:{
      hpfHz:80,cleanup:{noise:30,deess:25,deessHz:6000,breath:15},
      pitchCorrection:{amount:0,target:'chromatic',speedMs:120,preserveVibrato:true},
      eq:{low:1,mid:0,high:1},air:20,compression:'light',doubler:0,ducking:20,
      reverb:10,reverbOptions:{space:'studio',decay:.4,preDelayMs:8},reverbTone:{brightness:-5,width:65},
      echo:echo(),normalize:true,
    },
    softening:'off',
  },
};
