import {localizedConfirm} from './i18n.mjs';
import {guideOut} from './mono-output.mjs';
import {revealPlayerVideo} from './player-view.mjs';
import {segmentDraft,validateSegmentDraft,normalizeSegmentNames,splitSegment,moveBoundary,mergeBoundary,formatSegmentTime as fmt,parseSegmentTime,missingSegmentRanges,composeSegmentVoice,segmentMixMetadata,ORIGINAL_SEGMENT_SOURCE,isOriginalSegmentSource,originalSegmentRanges} from './recording-segments.mjs';
import {remixRecording,wavBlob,delaySeconds,originalVocalRanges} from './recording-process.mjs';
import {recordingSceneDefaultsVersion} from './recording-scenes.mjs';
import {createRenderedRecordingPreview} from './recording-live-preview.mjs';
import {guideStems,syncGuideSelect,guideModeLabel,keyText} from './song-key.mjs';

const DELAY_KEY='sign2mv.segment-delay.v1';

export function createSegmentRecording(options) {
  const $=id=>document.getElementById('segment-'+id),store=options.recording.store;
  const sectionHome=document.createComment('segment controls home');$('section').before(sectionHome);
  let enabled=false,draft=null,key=null,rows=[],selected=0,boundary=1,history=[],savedText=null,partOptionsKey=null,boundaryOptionsKey=null;
  let work=false,capture=null,serial=0,loading=0,ending=Promise.resolve(),loop=false,previewEnd=null,audioEnd=null,trial=null,trialURL=null,conflict=false;
  let takeURL=null,takeRequest=0,takeLoading=false,takeSourceId=null,takeMode='mix';
  const takeModeIds=['take-mode-selected'];
  const takeModeLabel=()=>takeMode==='mix'?'人聲＋伴樂／和音':'純人聲';
  let guideMode='original';
  const guideModeIds=['guide-mode'];
  const status=text=>{$('status').textContent=text;},busy=()=>work||!!capture,reference=()=>options.reference(),part=()=>draft?.parts[selected];
  const previewOptions={settings:()=>options.recording.balanceSettings(),onError:error=>status('試聽無法播放：'+error.message)};
  const takePreview=createRenderedRecordingPreview($('take-audio'),previewOptions),trialPreview=createRenderedRecordingPreview($('audio'),previewOptions);
  const clearResult=text=>{$('clear-result').textContent=text;$('clear-result').hidden=!text;};
  const storageKey=()=>`karaoke.segment-draft.v1.${key}`;
  // Selection is a per-song UI preference, separate from shared draft edits.
  // Store the stable part ID so boundary edits cannot select a different take.
  const selectionKey=()=>`karaoke.segment-selection.v1.${key}`;
  const visibleSelection=()=>{
    const value=$('part').value,index=Number(value);
    return value!==''&&Number.isInteger(index)&&draft?.parts[index]?index:null;
  };
  const visibleBoundary=()=>{
    const value=$('boundary').value,index=Number(value);
    return value!==''&&Number.isInteger(index)&&index>=1&&index<(draft?.parts?.length||0)?index:null;
  };
  const defaultBoundaryFor=index=>draft&&draft.parts.length>1?Math.min(draft.parts.length-1,Math.max(1,index+1)):1;
  const selectSegmentIndex=index=>{
    if(!draft||!Number.isInteger(index)||index<0||index>=draft.parts.length)return;
    selected=index;boundary=defaultBoundaryFor(index);loop=false;render();
  };
  const selectBoundaryIndex=(index,{renderNow=true}={})=>{
    if(!draft||draft.parts.length<=1||!Number.isInteger(index)||index<1||index>=draft.parts.length)return;
    const changed=boundary!==index;boundary=index;
    if(changed||(selected!==index-1&&selected!==index)){selected=index-1;loop=false;}
    if(renderNow)render();
  };
  const takeName=row=>{
    const name=row.segmentTake?.name;
    return /^第\s*\d+\s*段(?:（後段）)*$/.test(name)?draft?.parts.find(p=>p.id===row.segmentTake.partId)?.name||name:name;
  };
  function persist(undoHistory=history){
    if(!draft)return;
    if(conflict||localStorage.getItem(storageKey())!==savedText){conflict=true;throw Error('另一分頁已更新這份草稿，請重新整理頁面後繼續；錄音仍保留。');}
    validateSegmentDraft(draft);const text=JSON.stringify({...draft,undoHistory,savedAt:Date.now()});localStorage.setItem(storageKey(),text);savedText=text;
  }
  function invalidate(){
    clearTakePreview();
    trialPreview.clear();
    audioEnd=null;
    $('audio').pause();$('audio').removeAttribute('src');$('audio').load();$('audio').hidden=true;
    if(trialURL)URL.revokeObjectURL(trialURL);trialURL=null;trial=null;$('export').disabled=$('download').disabled=true;
  }
  function clearTakePreview(){
    takeRequest++;takeLoading=false;takeSourceId=null;
    takePreview.clear();
    const audio=$('take-audio');audio.pause();audio.removeAttribute('src');audio.load();audio.hidden=true;
    if(takeURL)URL.revokeObjectURL(takeURL);takeURL=null;
  }
  function showPlayer(){
    revealPlayerVideo();
  }
  async function listenTake(){
    if(busy()||takeLoading||!enabled)return;
    const current=part();
    const isOrig=isOriginalSegmentSource(current?.takeId);
    const row=isOrig?null:validRows().find(r=>r.id===current?.takeId&&r.segmentTake);
    if(!isOrig&&!row)throw Error('本段尚未選用錄音，請先錄這一段，或在右側挑選演唱版本。');
    const mode=takeMode,delay=Number($('delay').value),balance=options.recording.balanceSettings();
    const ref=isOrig?structuredClone(reference()):structuredClone(row.post.reference);
    if(isOrig&&!ref)throw Error('請先載入歌曲基準後再試聽原音檔。');
    if(!isOrig&&mode==='mix')delaySeconds(delay);
    if(!isOrig&&mode==='mix'&&!reference()?.hasPreview)throw Error('加入伴樂需要已保存的伴奏音軌，請先補建音軌，或改選「純人聲」。');
    if(isOrig&&ref.pitchShift&&!ref.hasPreview)throw Error('升降 Key 版本試聽原音檔需要已保存的分離音軌，請先補建音軌。');
    clearTakePreview();loop=false;previewEnd=null;options.player()?.pauseVideo?.();options.pauseOther();$('audio').pause();
    const request=takeRequest,cancelled=()=>request!==takeRequest||!enabled||busy();takeSourceId=isOrig?ORIGINAL_SEGMENT_SOURCE:row.id;takeLoading=true;render();
    status(isOrig?`正在準備本段原音檔試聽：${current.name}…`:`正在準備本段試聽：${takeModeLabel()}…`);
    let decoder;
    try{
      if(isOrig){
        decoder=new AudioContext({sampleRate:48000,sinkId:{type:'none'}});
        const buffers=[];
        for(const stem of ref.pitchShift?['accompaniment','vocals']:['original']){
          const bytes=await options.loadStem(ref,stem);if(cancelled())return;
          buffers.push(await decoder.decodeAudioData(bytes));if(cancelled())return;
        }
        const rate=buffers[0].sampleRate,s0=Math.max(0,Math.floor(current.start*rate)),s1=Math.min(buffers[0].length,Math.max(s0+1,Math.ceil(current.end*rate)));
        const channels=Math.max(...buffers.map(b=>b.numberOfChannels)),len=Math.max(1,s1-s0);
        const clip=new AudioBuffer({numberOfChannels:channels,length:len,sampleRate:rate});
        for(let c=0;c<channels;c++){
          const out=clip.getChannelData(c);
          for(const buf of buffers){const src=buf.getChannelData(Math.min(c,buf.numberOfChannels-1));const avail=Math.min(len,Math.max(0,src.length-s0));for(let i=0;i<avail;i++)out[i]+=src[s0+i];}
        }
        const wav=wavBlob(clip);if(cancelled())return;
        takeURL=URL.createObjectURL(wav);$('take-audio').src=takeURL;$('take-audio').hidden=false;
        await $('take-audio').play();
        if(request===takeRequest)status(`正在試聽本段原音檔：${current.name}（含配樂、原唱與和音，不套用歌聲校正）。`);
        return;
      }
      const blob=await store.blob(row,'voice');
      if(cancelled())return;
      if(!blob.size)throw Error('無法讀取本段人聲錄音，請確認歌曲庫。');
      // Pure voice is the saved microphone track itself, without the mixing path.
      if(mode==='voice'){
        takeURL=URL.createObjectURL(blob);$('take-audio').src=takeURL;$('take-audio').hidden=false;
        await $('take-audio').play();
        if(request===takeRequest)status('正在播放本段原始人聲錄音，不加入伴樂、不套用音量平衡或延時校正。');
        return;
      }
      decoder=new AudioContext({sampleRate:48000,sinkId:{type:'none'}});
      const raw=await decoder.decodeAudioData(await blob.arrayBuffer()),tracks=[];
      if(cancelled())return;
      if(mode==='mix'){
        if(!row.post.segments?.length)throw Error('此錄音缺少歌曲時間資訊，請改選「純人聲」。');
        // [SIGN2MV] a take of the last part records a little past the end of the song (stop latency): the stems
        // only have to cover the song, the mix already stops each track at its end
        const requiredEnd=Math.min(Math.max(...row.post.segments.map(s=>s.songTime+s.duration)),ref.duration||Infinity);
        for(const stem of ['accompaniment',...(ref.vocalMode==='lead'?['backing']:[])]){
          const bytes=await options.loadStem(ref,stem);if(cancelled())return;
          const buffer=await decoder.decodeAudioData(bytes);if(cancelled())return;
          if(buffer.duration<requiredEnd-.15)throw Error('伴樂長度不足，請補建完整音軌，或改選「純人聲」。');
          tracks.push(buffer);
        }
      }
      // Keep this take's recording-to-song map so accompaniment starts at the
      // recorded section, including any pauses; correction moves only the voice.
      const meta=await segmentMixMetadata(raw,{...row,mode,seconds:raw.duration,sourceSeconds:raw.duration,postEdit:{version:1,start:0,end:raw.duration,fadeIn:0,fadeOut:0}},balance);if(cancelled())return;
      const preview=wavBlob(await remixRecording(raw,tracks,meta,delay));if(cancelled())return;
      takePreview.set({raw,tracks,meta,ms:delay});
      takeURL=URL.createObjectURL(preview);$('take-audio').src=takeURL;$('take-audio').hidden=false;
      await $('take-audio').play();
      if(request===takeRequest)status(`正在試聽本段錄音：${takeModeLabel()} · 歌聲校正 ${delay} ms。可邊聽邊調人聲與伴樂音量，不必重錄。`);
    }catch(e){if(request===takeRequest){clearTakePreview();throw e;}}
    finally{if(decoder)await decoder.close().catch(()=>{});if(request===takeRequest)takeLoading=false;render();}
  }
  async function deleteTake(){
    if(busy()||conflict||!enabled)return;
    const row=validRows().find(r=>r.id===part()?.takeId&&r.segmentTake);
    if(!row)return;
    const uses=draft.parts.filter(p=>p.takeId===row.id).length;
    if(!localizedConfirm(`刪除「${takeName(row)} · ${new Date(row.created).toLocaleString()} · ${row.seconds.toFixed(1)} 秒」這一版錄音？\n目前有 ${uses} 段選用此版本，刪除後需重新挑選。\n此版人聲及錄音檔會刪除，無法復原；其他版本與已另存成品保留。`))return;
    persist();work=true;invalidate();loop=false;previewEnd=null;options.player()?.pauseVideo?.();options.pauseOther();render();options.changed();
    let deleted=false;
    try{
      await store.delete(row.id);deleted=true;rows=rows.filter(r=>r.id!==row.id);
      // Undo can restore boundaries, but must never restore a deleted source choice.
      for(const plan of [draft,...history]){if(plan.baseId===row.id)plan.baseId=null;for(const p of plan.parts)if(p.takeId===row.id)p.takeId=null;}
      persist();await options.recording.refresh();status('已刪除此版錄音。請重新挑選本段版本或重新錄製；其他錄音與已另存成品保留。');
    }catch(e){throw Error((deleted?'此版錄音已刪除，但草稿或列表更新失敗：':'未能完成刪除：')+e.message);}
    finally{work=false;render();options.changed();}
  }
  const songTakes=()=>rows.filter(r=>r.segmentTake&&!r.segmentComposition&&r.post?.reference?.cacheId===key&&r.segmentTake.key===key);
  async function deleteSongTakes(){
    if(busy()||conflict||!enabled||!draft)return;
    work=true;render();options.changed();clearResult('正在讀取要清除的分段錄音清單…');
    let deleted=0;
    try{
      // Read a fresh list, then delete only the explicitly confirmed song's segment sources.
      rows=await store.list();const targets=songTakes();
      if(!targets.length){const text='此歌曲的分段錄音已清空，目前剩餘 0 筆。';status(text);clearResult(text);return;}
      if(!localizedConfirm(`清除「${reference().title}」的全部 ${targets.length} 筆分段錄音？\n包含各段所有演唱版本，刪除後無法復原。\n段落分界、其他歌曲、整首錄音及錄音後處理中的已存成品都會保留。`)){clearResult('已取消清除，錄音保留。');return;}
      persist();invalidate();loop=false;previewEnd=null;options.player()?.pauseVideo?.();options.pauseOther();
      clearResult(`正在清除 ${targets.length} 筆分段錄音…`);
      const failed=[];let processed=0;
      for(const row of targets){
        try{await store.delete(row.id);}catch(e){failed.push(e.message);continue;}
        finally{clearResult(`正在清除分段錄音：${++processed}／${targets.length} 筆${failed.length?`，${failed.length} 筆失敗`:''}…`);}
        deleted++;rows=rows.filter(r=>r.id!==row.id);
        for(const plan of [draft,...history]){if(plan.baseId===row.id)plan.baseId=null;for(const p of plan.parts)if(p.takeId===row.id)p.takeId=null;}
      }
      clearResult(`已處理 ${processed}／${targets.length} 筆，正在更新錄音清單…`);persist();await options.recording.refresh();
      const text=failed.length?`已清除 ${deleted} 筆分段錄音，${failed.length} 筆未能清除，可重試。${failed[0]}`:`已清除此歌曲的 ${deleted} 筆分段錄音。清除完成，目前剩餘 0 筆。段落分界保留，可重新錄製；其他歌曲、整首錄音與後處理成品都保留。`;
      status(text);clearResult(text);
    }catch(e){const text=`已清除 ${deleted} 筆分段錄音；未能完成清除或列表更新：${e.message}`;clearResult(text);throw Error(text);}
    finally{work=false;render();options.changed();}
  }
  function change(fn){
    if(busy()||!draft)return;const old=structuredClone(draft);
    try{fn();if(JSON.stringify(draft)===JSON.stringify(old)){render();return;}const nextHistory=[...history,old].slice(-40);persist(nextHistory);history=nextHistory;invalidate();render();status('分界與版本選擇已保存。原始錄音保留。');}
    catch(e){draft=old;render();status(e.message);}
  }
  const currentTime=()=>Number(options.player()?.getCurrentTime?.())||0;
  const validRows=()=>rows.filter(r=>r.complete&&r.rawBytes&&r.post?.reference?.cacheId===key&&Math.abs((r.post.reference.duration||0)-(draft?.duration||0))<.15);
  const option=(select,value,text)=>select.append(new Option(text,value));
  function originalChange(fn){
    if(busy()||conflict||!draft)return;
    const old=structuredClone(draft);
    try{fn();draft.originalVocalRanges=originalVocalRanges(draft.originalVocalRanges,draft.duration);persist();invalidate();render();status('原唱區間已保存，請重新試合完整一版。');}
    catch(e){draft=old;render();status(e.message);}
  }
  function renderOriginal(locked){
    const ranges=draft?.originalVocalRanges||[];
    $('original-count').textContent=ranges.length?`（${ranges.length} 段）`:'（未設定）';
    $('original-ranges').replaceChildren();
    ranges.forEach((range,index)=>{
      const row=document.createElement('div');row.className='original-vocal-range';
      for(const [field,label] of [['start','開始'],['end','結束']]){
        const wrap=document.createElement('label');wrap.textContent=`${index+1} · ${label}`;
        const input=document.createElement('input');input.type='text';input.value=fmt(range[field]);input.disabled=locked;
        input.onchange=()=>{const value=input.value;originalChange(()=>draft.originalVocalRanges[index][field]=parseSegmentTime(value));};wrap.append(input);row.append(wrap);
      }
      const mode=document.createElement('select');mode.setAttribute('aria-label',`第 ${index+1} 個原唱區間的播放方式`);
      option(mode,'duet','原唱＋我的錄音');option(mode,'original','只用原唱');mode.value=range.mode;mode.disabled=locked;
      mode.onchange=()=>{const value=mode.value;originalChange(()=>draft.originalVocalRanges[index].mode=value);};row.append(mode);
      const remove=document.createElement('button');remove.type='button';remove.className='secondary';remove.textContent='刪除';remove.setAttribute('aria-label',`刪除第 ${index+1} 個原唱區間`);remove.disabled=locked;remove.onclick=()=>originalChange(()=>draft.originalVocalRanges.splice(index,1));row.append(remove);$('original-ranges').append(row);
    });
    $('original-help').textContent=$('output').value==='voice'?'目前選擇純人聲：不加入原唱，也不套用「只用原唱」替換。設定仍保留。':!reference()?.hasPreview?'需先準備並保留歌曲分離音軌，才能加入原唱。':'設定隨本歌曲草稿保存；調整後請重新試合。原唱使用歌曲目前的 Key，不套用收音延時校正。';
  }
  // the trial-mix choices: "without backing vocals" only exists for a lead/backing version; in a plain version the
  // backing vocals are part of the vocal stem, so the accompaniment has none and "伴樂／和音" would mislead
  function outputLabel(value){return value==='voice'?'純人聲':value==='mix-nobacking'?'人聲＋伴樂（不加和音）':reference()?.vocalMode==='lead'?'人聲＋伴樂／和音':'人聲＋伴樂';}
  function syncOutputOptions(){
    const select=$('output'),lead=reference()?.vocalMode==='lead',nb=select.querySelector('option[value="mix-nobacking"]');
    nb.hidden=nb.disabled=!lead;if(!lead&&select.value==='mix-nobacking')select.value='mix';
    select.querySelector('option[value="mix"]').textContent=outputLabel('mix');
  }
  function render(){
    syncOutputOptions();
    followLatency();
    const ref=reference(),locked=busy()||conflict;
    $('open').disabled=!ref||busy();$('open').hidden=enabled;$('whole').hidden=!enabled;$('whole').disabled=busy();$('tools').hidden=!enabled;
    $('mode-label').textContent=enabled?'錄音模式 · 不計整首分數':'整首評分模式';
    const playerSection=document.getElementById('player-section');
    playerSection.classList.toggle('segment-active',enabled);playerSection.parentElement.classList.toggle('segment-layout',enabled);$('side').hidden=$('player-tools').hidden=!enabled;
    // Move controls only; reparenting the YouTube iframe would interrupt playback.
    if(enabled&&$('section').parentElement===playerSection)playerSection.after($('section'));
    else if(!enabled&&$('section').parentElement!==playerSection)sectionHome.after($('section'));
    $('section').classList.toggle('card',enabled);
    for(const panel of [$('tools'),$('side'),$('transport')])for(const node of panel.querySelectorAll('button,input,select'))node.disabled=locked||!draft;
    const balance=options.recording.balanceSettings();$('manual').checked=balance.manual;
    for(const name of ['voice','backing']){$(name+'-level').value=balance[name];$(name+'-value').textContent=balance[name]+'%';$(name+'-level').disabled=locked||!draft||!balance.manual;}
    $('balance-help').textContent=balance.manual?'手動比例＋自動微調：音量可調 0–200%，兩路各自最多修正 ±3 dB，0% 保持靜音。':'自動平衡：人聲 75%、伴樂 45% 為基準，各自最多修正 ±6 dB；下方手動數值不參與。';
    $('stop').disabled=!capture;$('download').disabled=locked||!trial;$('export').disabled=locked||!trial||!!trial.saved;
    $('delete-song-takes').disabled=locked||!draft||!songTakes().length;
    $('export').textContent=trial?.saved?'已存到錄音後處理':'存到錄音後處理';
    if(draft){
      selected=Math.max(0,Math.min(selected,draft.parts.length-1));boundary=Math.max(1,Math.min(boundary,draft.parts.length-1));
      try{if(localStorage.getItem(selectionKey())!==part().id)localStorage.setItem(selectionKey(),part().id);}catch{}
    }
    $('record').textContent=draft?`錄製第 ${selected+1} 段`:'錄這一段';
    const isOrig=isOriginalSegmentSource(part()?.takeId);
    $('use-original').textContent=draft?(isOrig?`✓ 第 ${selected+1} 段已用原音檔（再按取消）`:`使用第 ${selected+1} 段原音檔`):'使用原音檔';
    $('use-original').setAttribute('aria-pressed',String(isOrig));
    $('use-original').disabled=locked||!draft||!ref||(!!ref.pitchShift&&!ref.hasPreview);
    if(takeSourceId&&takeSourceId!==part()?.takeId)clearTakePreview();
    const take=isOrig?null:validRows().find(r=>r.id===part()?.takeId&&r.segmentTake);
    $('listen-selected').disabled=locked||takeLoading||(!take&&!isOrig);
    $('delete-selected').disabled=locked||!take;
    for(const id of takeModeIds){$(id).value=takeMode;$(id).disabled=locked||!draft;}
    for(const id of guideModeIds){syncGuideSelect($(id),reference());if($(id).value!==guideMode&&guideMode==='lead'&&reference()?.vocalMode!=='lead')guideMode='original';$(id).value=guideMode;$(id).disabled=locked||!draft;}
    $('take-info').textContent=isOrig?`本段採用原始音檔（含配樂、原唱與和音，免錄音）；若改按「錄製第 ${selected+1} 段」錄完保存會自動覆蓋成你的錄音。`:take?`本段錄音：${takeName(take)} · ${new Date(take.created).toLocaleTimeString()} · ${takeModeLabel()} · ${takeMode==='voice'?'直接播放原始收音':`歌聲校正 ${$('delay').value} ms（含起唱與尾音餘量）`}${take.diagnostics?.status==='incomplete'?' · 診斷未完整保存：'+take.diagnostics.error:take.diagnostics?.status==='saved'?' · 診斷已保存':''}`:'本段尚未選用錄音；錄完保存後即可試聽，也可在右側挑選已錄版本，或改用此段原音檔。';
    renderOriginal(locked||!draft);
    if(!draft)return;
    const p=part();$('song').dataset.i18nUser='';$('song').textContent=ref?.title||'';$('seek').max=draft.duration;
    $('selected-summary').textContent=`${p.name} · ${fmt(p.start)}–${fmt(p.end)}`;
    const choices=JSON.stringify(draft.parts.map(({id,name,start,end})=>[id,name,start,end]));
    // Player/inventory updates must not rebuild an open native selection menu.
    if(choices!==partOptionsKey){$('part').replaceChildren();draft.parts.forEach((p,i)=>option($('part'),String(i),`${p.name} · ${fmt(p.start)}–${fmt(p.end)}`));partOptionsKey=choices;}
    if($('part').value!==String(selected))$('part').value=String(selected);
    $('name').value=p.name;
    const hasBoundary=draft.parts.length>1;
    const boundaryChoices=JSON.stringify(draft.parts.slice(1).map((partItem,i)=>[i+1,partItem.start]));
    if(boundaryChoices!==boundaryOptionsKey){$('boundary').replaceChildren();draft.parts.slice(1).forEach((partItem,i)=>option($('boundary'),String(i+1),`${i+1}（第 ${i+1}／${i+2} 段）｜${fmt(partItem.start)}`));boundaryOptionsKey=boundaryChoices;}
    if(hasBoundary&&$('boundary').value!==String(boundary))$('boundary').value=String(boundary);
    for(const id of ['boundary','boundary-time','step','earlier','later','boundary-play','merge','merge-all'])$(id).disabled=locked||!hasBoundary;
    $('boundary-time').value=hasBoundary?fmt(draft.parts[boundary].start):'00:00.000';$('undo').disabled=locked||(!history.length&&!hasBoundary);
    $('timeline').replaceChildren();
    draft.parts.forEach((p,i)=>{
      const b=document.createElement('button');const partOrig=isOriginalSegmentSource(p.takeId);b.type='button';b.className='segment-block'+(i===selected?' selected':'')+(partOrig?' use-original':'')+(capture&&capture.partId===p.id?' recording':'');b.style.width=(p.end-p.start)/draft.duration*100+'%';b.textContent=partOrig?`${i+1} 原`:String(i+1);b.title=`${p.name} ${fmt(p.start)}–${fmt(p.end)}${partOrig?'（使用原音檔）':''}`;b.setAttribute('aria-label',b.title);b.setAttribute('aria-pressed',String(i===selected));b.disabled=locked;b.onclick=()=>{if(busy()||conflict)return;selectSegmentIndex(i);};$('timeline').append(b);
      if(i){const marker=document.createElement('button');marker.type='button';marker.className='segment-marker'+(i===boundary?' selected':'');marker.style.left=p.start/draft.duration*100+'%';marker.title=`${i}（第 ${i}／${i+1} 段）｜${fmt(p.start)}`;marker.setAttribute('aria-label',`拖曳分界 ${i}，${fmt(p.start)}`);marker.setAttribute('aria-pressed',String(i===boundary));marker.disabled=locked;marker.textContent='│';marker.onclick=()=>{if(busy()||conflict)return;selectBoundaryIndex(i);};
        marker.onkeydown=e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();selectBoundaryIndex(i,{renderNow:false});change(()=>moveBoundary(draft,i,p.start+(e.key==='ArrowRight'?1:-1)*Number($('step').value)));}};
        marker.onpointerdown=e=>{if(locked)return;e.preventDefault();marker.setPointerCapture(e.pointerId);const rect=$('timeline').getBoundingClientRect();let t=p.start;marker.onpointermove=ev=>{t=Math.max(draft.parts[i-1].start+.1,Math.min(p.end-.1,(ev.clientX-rect.left)/rect.width*draft.duration));marker.style.left=t/draft.duration*100+'%';$('boundary-time').value=fmt(t);};marker.onpointerup=()=>{marker.onpointermove=null;selectBoundaryIndex(i,{renderNow:false});change(()=>moveBoundary(draft,i,t));};marker.onpointercancel=()=>render();};$('timeline').append(marker);}
    });
    const eligible=validRows();
    $('take').replaceChildren();option($('take'),'','尚未選用錄音／未錄處留空');option($('take'),ORIGINAL_SEGMENT_SOURCE,'🎵 使用原音檔（含配樂、原唱與和音）');
    const partTakes=eligible.filter(r=>r.segmentTake?.partId===p.id);
    partTakes.forEach(r=>option($('take'),r.id,`${takeName(r)} · ${new Date(r.created).toLocaleString()} · ${r.seconds.toFixed(1)} 秒`));
    // Preserve an existing choice inherited by splitting or an older draft, without offering other sections' takes.
    const inherited=p.takeId&&!isOriginalSegmentSource(p.takeId)&&!partTakes.some(r=>r.id===p.takeId)?eligible.find(r=>r.id===p.takeId):null;
    if(p.takeId&&!isOriginalSegmentSource(p.takeId)&&![...$('take').options].some(o=>o.value===p.takeId))option($('take'),p.takeId,inherited?`沿用已選錄音 · ${takeName(inherited)||inherited.title} · ${new Date(inherited.created).toLocaleString()}`:'已選版本未找到');$('take').value=p.takeId||'';
    $('take-count').textContent=`本段共有 ${partTakes.length} 個錄音版本，全部列出；可重錄多次，也可切換為使用原音檔。${inherited?'另保留草稿原先選用的錄音，可改選本段版本。':''}`;
    const missing=missingSegmentRanges(draft,eligible,Number($('delay').value)||0,$('output').value!=='voice');
    const origCount=draft.parts.filter(x=>isOriginalSegmentSource(x.takeId)).length;
    $('coverage').textContent=missing.length?`待補錄或涵蓋不足：${missing.join('、')}。可改選本段版本、設為使用原音檔，或明確勾選保留靜音。`:(origCount?`所有段落已就緒（含 ${origCount} 段使用原音檔）；可試合完整版本。`:'所有段落都有可用人聲；可試合完整版本。');
    $('loop').setAttribute('aria-pressed',String(loop));$('loop').textContent=loop?'停止循環練唱':'循環練唱本段';$('record').disabled=!!capture||conflict||!ref||(guideMode!=='original'&&!ref.hasPreview);
  }
  async function refresh(){const request=++loading,currentKey=key,list=await store.list();if(request!==loading||currentKey!==key)return;rows=list;render();}
  // [2026-11-24] A key changes the pitch only, so song times line up across the keys of one version (cacheId
  // <base> and <base>_key_<m|p><n>[_t|_f]). A key opened for the first time (no saved draft) starts from the
  // boundaries and part names of the key last changed; takes are not carried (each key has its own recordings) and
  // 「復原分界」 goes back to one part. Old drafts have no save time; the original key is then preferred.
  function siblingBoundaries(ref){
    const base=String(ref.sourceCacheId||String(ref.cacheId).replace(/_key_[mp]\d{1,2}(_[tf])?$/,'')),prefix='karaoke.segment-draft.v1.';let best=null;
    const later=(a,b)=>{for(let k=0;k<a.length;k++)if(a[k]!==b[k])return a[k]>b[k];return false;};
    for(let i=0;i<localStorage.length;i++){
      const name=localStorage.key(i);if(!name?.startsWith(prefix+base))continue;
      const id=name.slice(prefix.length),m=id===base?[]:/^_key_([mp])(\d{1,2})(_[tf])?$/.exec(id.slice(base.length));
      if(!m||id===ref.cacheId)continue;
      try{
        const {undoHistory,savedAt=0,...d}=JSON.parse(localStorage.getItem(name));validateSegmentDraft(d);
        if(d.key!==id||d.parts.length<2||Math.abs(d.duration-ref.duration)>.01)continue;
        const shift=m.length?(m[1]==='m'?-1:1)*Number(m[2]):0,rank=[savedAt,shift===0?1:0,d.parts.length];
        if(!best||later(rank,best.rank))best={draft:d,rank,label:keyText(shift,!!m[3],m[3]==='_f')};
      }catch{}
    }
    return best;
  }
  function referenceChanged(){
    const ref=reference(),next=ref?.cacheId||null;if(next===key){render();return;}
    serial++;loading++;enabled=false;loop=false;previewEnd=null;invalidate();key=next;draft=null;rows=[];history=[];selected=0;boundary=1;partOptionsKey=null;boundaryOptionsKey=null;conflict=false;clearResult('');
    if(next){try{
      savedText=localStorage.getItem(storageKey());
      const {undoHistory=[],savedAt:ignoredSavedAt,...stored}=savedText?JSON.parse(savedText):segmentDraft(ref);
      draft=normalizeSegmentNames(validateSegmentDraft(stored));
      // The full-song base workflow is retired; keep recordings and explicit per-part choices.
      draft.baseId=null;
      if(draft.key!==next||Math.abs(draft.duration-ref.duration)>.01)throw Error('歌曲範圍與草稿不同，請載入原先版本。');
      try{selected=Math.max(0,draft.parts.findIndex(p=>p.id===localStorage.getItem(selectionKey())));}catch{}
      boundary=defaultBoundaryFor(selected);
      // Old drafts have no history. Invalid history must not prevent loading the saved draft.
      try{history=Array.isArray(undoHistory)?undoHistory.slice(-40).map(item=>{
        const {undoHistory:ignored,...snapshot}=item;validateSegmentDraft(snapshot);
        snapshot.baseId=null;
        if(snapshot.key!==next||Math.abs(snapshot.duration-draft.duration)>.01)throw Error('復原紀錄歌曲不同。');
        return normalizeSegmentNames(snapshot);
      }):[];}catch{history=[];}
      let inherited=null;
      if(!savedText)try{
        const from=siblingBoundaries(ref);
        if(from){
          const empty=structuredClone(draft);
          draft.parts=from.draft.parts.map(p=>({id:crypto.randomUUID(),name:p.name,autoName:!!p.autoName,start:p.start,end:p.end,takeId:null}));
          draft.parts.at(-1).end=draft.duration;normalizeSegmentNames(validateSegmentDraft(draft));
          persist([empty]);history=[empty];inherited=from;
        }
      }catch{draft=segmentDraft(ref);history=[];}
      status(inherited?`已沿用「${inherited.label}」的分界（${draft.parts.length} 段）。這個 Key 的錄音要重新錄；不需要這些分界，按「復原分界」回到整首一段。`
        :savedText?'已讀取分段草稿。':'可開啟錄音模式，邊播放邊加入分界。');refresh().catch(e=>status(e.message));
    }catch(e){draft=null;status('無法開啟草稿：'+e.message);}}
    else status('載入歌曲後，可開啟錄音模式。');render();
  }
  function enter(){
    if(busy()||!draft)return;if(!options.canEnter()){status('請先結束並結算目前的整首演唱，再使用錄音模式。');return;}
    options.player()?.pauseVideo?.();options.pauseOther();enabled=true;render();options.changed();status('錄音模式已開啟。播放中按「在此分段」，稍後可拖曳或精確調整時間。');
  }
  function leave(){if(busy())return false;clearTakePreview();enabled=false;loop=false;previewEnd=null;$('audio').pause();options.player()?.pauseVideo?.();render();options.changed();return true;}
  async function seek(time,cancelled=()=>false){
    const p=options.player();if(!p?.seekTo)throw Error('播放器尚未就緒。');p.pauseVideo();const deadline=performance.now()+10000;let requested=false;
    while(performance.now()<deadline){if(cancelled())throw Error('分段操作已取消。');if(!requested&&[0,2,5,-1].includes(p.getPlayerState())){p.seekTo(time,true);requested=true;}if(requested&&Math.abs(p.getCurrentTime()-time)<.15)return;await new Promise(r=>setTimeout(r,50));}
    throw Error('播放器尚未確認跳到指定位置，請重試。');
  }
  function stopMonitor(c){for(const n of c?.nodes||[]){try{n.stop();}catch{}n.disconnect();}if(c)c.nodes=[];}
  function syncMonitor(c,time){
    if(!c?.monitor||!c.armed)return;if(c.nodes.length&&Math.abs(c.anchorTime+c.monitor.currentTime-c.anchorClock-time)<.12)return;
    stopMonitor(c);c.anchorTime=time;c.anchorClock=c.monitor.currentTime;
    for(const buffer of c.buffers){if(time>=buffer.duration)continue;const n=c.monitor.createBufferSource();n.buffer=buffer;n.connect(guideOut(c.monitor));n.start(c.anchorClock,Math.max(0,time));c.nodes.push(n);}
  }
  async function stop(error=null){
    // [SIGN2MV] only a segment capture is ended here. The microphone stopping (「停止收音」, native capture
    // interrupted) also calls this; bumping the request number with no capture silently dropped a running
    // 試合 and left 「正在讀取各段乾淨人聲並試合…」 on screen.
    loop=false;previewEnd=null;const c=capture;if(!c)return ending;serial++;
    capture=null;c.armed=false;work=true;stopMonitor(c);options.player()?.pauseVideo?.();
    status('正在保存本段錄音…保存完成前不能錄下一段。');render(); // [SIGN2MV] the record button used to stay silent meanwhile
    const stopped=options.recording.stop(error); // Drain PCM before microphone/context is released.
    ending=(async()=>{
      try{const row=await stopped;if(row?.segmentTake?.captureId===c.captureId&&draft?.key===c.key){rows=[row,...rows.filter(r=>r.id!==row.id)];const p=draft.parts.find(p=>p.id===c.partId);if(p)p.takeId=row.id;persist();invalidate();status(row.diagnostics?.status==='incomplete'?`本段錄音已保留，但診斷未完整保存：${row.diagnostics.error}。`:'本段已保存，可按「試聽本段錄音」立即聽這一版，也可切換演唱版本；原先錄音保留。'+(row.diagnostics?.status==='saved'?' 診斷已確認保存。':''));}else status(error?(error.message?`本段收音中斷：${error.message} 請再按「錄這一段」重錄。`:'本段收音中斷，請查看錄音狀態中的保留片段。'):'沒有完成新的錄音；既有版本保留。');} // [SIGN2MV] say why the take was not kept
      catch(e){status('錄音已停止；草稿／保存狀態請確認：'+e.message);}
      finally{if(c.monitor)await c.monitor.close().catch(()=>{});if(c.wasMuted)c.player.mute?.();else c.player.unMute?.();work=false;render();options.changed();}
    })();
    // [SIGN2MV] like a whole-song take: once this segment is saved the microphone is closed; 「錄這一段」 opens it
    // again. Left open, the idle input could be cut off while 試合 loaded the computer.
    ending.then(()=>{if(!capture&&options.micReady())return options.stopMic?.('本段已錄完，收音已關閉；按「錄這一段」會自動重新開啟。');}).catch(()=>{});
    return ending;
  }
  async function record(){
    // [SIGN2MV] a press while the last take is still being saved did nothing at all
    if(capture)throw Error('正在錄製這一段；要重錄請先按「停止」。');
    if(work)throw Error('上一個動作還在處理（保存錄音或試合），完成後再按一次錄音按鈕。');
    if(!enabled||!draft)return;if(!options.canEnter())throw Error('請先結束整首演唱。');
    if(!$('preroll').checkValidity()){$('record-settings').open=true;$('preroll').reportValidity();throw Error('提前播放請輸入 0～60 的整數秒數。');}
    // Capture the visible choice before callbacks can refresh controls. Browser
    // restoration and native input/blur ordering need not emit a change event.
    const index=visibleSelection();if(index===null)throw Error('請先選擇要錄製的段落。');selected=index;
    persist();
    const ref=structuredClone(reference()),p=structuredClone(part()),request=++serial,player=options.player();
    const c={key,part:p,partId:p.id,captureId:crypto.randomUUID(),player,guideMode,wasMuted:!!player.isMuted?.(),nodes:[],buffers:[],armed:false,monitor:null,start:Math.max(0,p.start-Number($('preroll').value)),end:Math.min(draft.duration,p.end+Number($('tail').value))};capture=c;
    options.pauseOther();invalidate();loop=false;previewEnd=null;render();options.changed();const cancelled=()=>request!==serial||capture!==c;
    showPlayer();
    try{
      player.pauseVideo();clearResult('');status(`正在準備本段${guideModeLabel(c.guideMode,ref)}帶唱與收音…`);
      if(c.guideMode!=='original'&&!ref.pitchShift){   // played from the separated tracks; the video is muted
        if(!ref.hasPreview)throw Error('這個帶唱方式需要已保存的分離音軌，請先補建音軌。');
        c.monitor=new AudioContext();await c.monitor.resume();
        const stems=guideStems(ref,c.guideMode);
        for(const stem of stems){const bytes=await options.loadStem(ref,stem);if(cancelled())return;c.buffers.push(await c.monitor.decodeAudioData(bytes));if(cancelled())return;}
        if(c.buffers.some(b=>b.duration<draft.duration-.15))throw Error('伴樂長度不足，請補建完整試聽音軌。');
      }
      if(!options.micReady())await options.startMic();if(cancelled())return;if(!options.micReady())throw Error('麥克風未就緒，請查看收音設定。');
      await options.recording.prepare(ref,()=>{}, {}, {mode:'voice',delayMs:0,segmentTake:{version:1,key,partId:p.id,captureId:c.captureId,name:p.name,start:p.start,end:p.end,guideMode:c.guideMode}});
      if(cancelled())return;await seek(c.start,cancelled);if(cancelled())return;
      player.setPlaybackRate?.(1);if(ref.pitchShift||c.guideMode!=='original')player.mute?.();else player.unMute?.();c.armed=true;player.playVideo();if(player.getPlayerState()===1)playerState(1);
      status(`準備起唱：${p.name}，${fmt(p.start)}–${fmt(p.end)} · ${guideModeLabel(c.guideMode,ref)}帶唱；到尾音餘量後自動保存。`);
    }catch(e){if(!cancelled()){await stop(e);status('無法完成本段錄音：'+e.message);}}
  }
  function playerState(state){if(state===1){clearTakePreview();$('audio').pause();options.recording.clearPreview();render();}const c=capture;if(!c?.armed)return;if(state===0){stop().catch(e=>status(e.message));return;}options.recording.playerState(state,currentTime());if(state===1)syncMonitor(c,currentTime());else stopMonitor(c);}
  // [SIGN2MV] the scoring choices a whole-song take stores (音域比對, 評分範圍, 評分難度), so a rescore of the
  // segment mix does not fall back to strict pitch
  function composeScoring(){const v=id=>document.getElementById(id)?.value;return {allowOctave:(v('pitch-mode')??'octave')==='octave',rangeMode:v('score-range')==='full'?'full':'performed',difficulty:v('score-difficulty')||'standard'};}
  async function compose(join=false){
    if(busy()||!draft||!enabled)return;const delay=Number($('delay').value);delaySeconds(delay);persist();
    const ref=structuredClone(reference()),plan=structuredClone(draft),out=$('output').value,mode=out==='voice'?'voice':'mix',balance=options.recording.balanceSettings(),request=++serial;
    // [SIGN2MV] "without backing vocals": the backing stem (lead/backing versions only) is left out of the mix and of
    // the saved recording's stems, so post-processing leaves it out too
    const noBacking=out==='mix-nobacking';
    work=true;loop=false;previewEnd=null;options.player()?.pauseVideo?.();options.pauseOther();invalidate();render();options.changed();
    const decoder=new AudioContext({sampleRate:48000,sinkId:{type:'none'}});
    try{
      status('正在讀取各段乾淨人聲並試合…');await refresh();const missing=missingSegmentRanges(plan,validRows(),delay,mode==='mix');
      if(missing.length&&!$('allow-gaps').checked)throw Error('尚未完整涵蓋：'+missing.join('、')+'。請補唱，或勾選「允許未錄範圍保留靜音」。');
      const fullOrigRanges=mode==='mix'?originalSegmentRanges(plan):[];
      const origPartsCount=plan.parts.filter(p=>isOriginalSegmentSource(p.takeId)).length;
      const sources=new Map();
      for(const id of new Set(plan.parts.map(p=>p.takeId).filter(id=>id&&!isOriginalSegmentSource(id)))){const meta=validRows().find(r=>r.id===id);if(!meta){if(!missing.length||$('allow-gaps').checked)continue;throw Error('找不到採用版本，請確認歌曲庫。');}const blob=await store.blob(meta,'voice');if(!blob.size)throw Error('乾淨人聲音檔無法讀取。');sources.set(id,{meta,audio:await decoder.decodeAudioData(await blob.arrayBuffer())});}
      if(!sources.size&&!(mode==='mix'&&(plan.originalVocalRanges?.length||fullOrigRanges.length)))throw Error('至少需錄好一段並選用錄音版本，或將段落設為使用原音檔。');
      const raw=composeSegmentVoice(plan,sources,{sampleRate:decoder.sampleRate,delayMs:delay}),voice=wavBlob(raw),tracks=[],stems=[];
      const subtractRanges=(list,holes)=>{let out=list.map(r=>({...r}));for(const h of holes)out=out.flatMap(r=>(h.end<=r.start||h.start>=r.end)?[r]:[...(h.start-r.start>=.1?[{...r,end:h.start}]:[]),...(r.end-h.end>=.1?[{...r,start:h.end}]:[])]);return out;};
      const ranges=originalVocalRanges(subtractRanges(plan.originalVocalRanges||[],fullOrigRanges),plan.duration),original=mode==='mix'&&ranges.length?{version:1,stem:ref.vocalMode==='lead'?'lead':'vocals',ranges}:null;
      let originalAudio=null;
      if(mode==='mix'){
        const needSeparated=Boolean(sources.size||ranges.length||ref.pitchShift||!fullOrigRanges.length);
        if((needSeparated||ref.pitchShift)&&!ref.hasPreview)throw Error('加入伴樂或原唱需要已保存的分離音軌。');
        const addStem=s=>{if(!stems.includes(s))stems.push(s);};
        if(needSeparated){addStem('accompaniment');if(ref.vocalMode==='lead'&&!noBacking)addStem('backing');}
        if(original)addStem(original.stem);
        if(fullOrigRanges.length){
          const fullStem=!ref.pitchShift?'original':(ref.vocalMode==='lead'&&!noBacking?'lead':'vocals');
          addStem(fullStem);
          originalAudio={version:1,stem:fullStem,ranges:fullOrigRanges};
        }
        for(const stem of stems){const b=await decoder.decodeAudioData(await options.loadStem(ref,stem));if(b.duration<plan.duration-.15)throw Error('分離音軌長度不足，請補建完整音軌。');tracks.push(b);}
      }
      const meta=await segmentMixMetadata(raw,{id:crypto.randomUUID(),title:ref.title+' · 分段合成',videoId:ref.videoId,created:Date.now(),mime:'audio/wav',rawMime:'audio/wav',rawBytes:voice.size,mode,stems,seconds:plan.duration,sourceSeconds:plan.duration,complete:true,appliedDelayMs:delay,recordingDelayMs:delay,postDefaults:recordingSceneDefaultsVersion,postEdit:{version:1,start:0,end:plan.duration,fadeIn:0,fadeOut:0},segmentComposition:{version:1,draft:plan,delayMs:delay,crossfadeSeconds:.012},post:{version:1,reference:ref,scoring:composeScoring(),offsetMs:delay,segments:[{offset:0,songTime:0,duration:plan.duration}],samples:[]}},balance);if(request!==serial||key!==plan.key)return;
      if(original)meta.post.originalVocals=original;
      if(originalAudio)meta.post.originalAudio=originalAudio;
      const mix=wavBlob(await remixRecording(raw,tracks,meta,delay,{edit:meta.postEdit}));meta.bytes=mix.size;if(request!==serial||key!==plan.key)return;
      trial={meta,mix,voice,raw,tracks,dirty:false};trialPreview.set({raw,tracks,meta,ms:delay});trialURL=URL.createObjectURL(mix);$('audio').src=trialURL;$('audio').hidden=false;$('audio').load();
      if(join){$('audio').currentTime=Math.max(0,part().start-3);audioEnd=Math.min(plan.duration,part().end+3);await $('audio').play();}
      status(`已試合完整 ${fmt(plan.duration)} · ${outputLabel(out)} · 歌聲校正 ${delay} ms${original?` · 原唱加入 ${ranges.length} 個區間`:''}${origPartsCount?` · 原音檔 ${origPartsCount} 段`:''}。目前為暫存試聽；滿意後按「存到錄音後處理」。`);
    }finally{await decoder.close().catch(()=>{});work=false;render();options.changed();}
  }
  function action(id,fn){$(id).addEventListener('click',()=>Promise.resolve().then(fn).catch(e=>status(e.message)));}
  action('original-current',()=>{if(part()){$('original-start').value=fmt(part().start);$('original-end').value=fmt(part().end);}});
  action('original-add',()=>originalChange(()=>{(draft.originalVocalRanges??=[]).push({start:parseSegmentTime($('original-start').value),end:parseSegmentTime($('original-end').value),mode:$('original-mode').value});}));
  action('open',enter);action('whole',leave);action('split',()=>change(()=>{selected=splitSegment(draft,currentTime());boundary=selected;}));
  action('undo',()=>{
    if(busy()||conflict||!draft||(!history.length&&draft.parts.length===1))return;
    const old=draft,hasHistory=history.length>0,nextHistory=history.slice(0,-1);
    try{
      draft=structuredClone(hasHistory?history.at(-1):draft);
      draft.originalVocalRanges=structuredClone(old.originalVocalRanges||[]);
      // Older saved drafts may have boundaries but no undo history. Remove the
      // last remaining boundary without adding an undo entry that would toggle it back.
      const different=!hasHistory&&draft.parts.at(-2).takeId!==draft.parts.at(-1).takeId;
      if(!hasHistory)mergeBoundary(draft,draft.parts.length-1);
      persist(nextHistory);history=nextHistory;invalidate();render();
      status(hasHistory?'已復原上一次分界／版本調整。':`已移除最後一道分界，剩 ${draft.parts.length} 段。原始錄音保留。${different?'合併的兩段使用不同版本，請重新挑選演唱版本。':''}`);
    }catch(e){draft=old;render();throw e;}
  });
  action('merge-all',()=>change(()=>{while(draft.parts.length>1)mergeBoundary(draft,1);selected=0;}));
  // [SIGN2MV] no "save draft" / "reload takes" buttons: every change already saves the draft, and the take list
  // is read again whenever the sing page is shown or gets focus (takes changed in another window or page)
  let autoRefreshAt=0;
  function autoRefresh(){
    const now=Date.now();if(now-autoRefreshAt<2000||!enabled||!key||capture||busy())return;
    autoRefreshAt=now;refresh().catch(()=>{});
  }
  document.addEventListener('visibilitychange',()=>{if(!document.hidden)autoRefresh();});
  window.addEventListener('focus',autoRefresh);
  window.addEventListener('message',event=>{if(event.origin===location.origin&&event.data?.type==='sign2mv:takes-changed')autoRefresh();});
  action('earlier',()=>change(()=>moveBoundary(draft,boundary,draft.parts[boundary].start-Number($('step').value))));action('later',()=>change(()=>moveBoundary(draft,boundary,draft.parts[boundary].start+Number($('step').value))));
  action('merge',()=>{const different=draft.parts[boundary-1].takeId!==draft.parts[boundary].takeId;change(()=>mergeBoundary(draft,boundary));if(different)status('已移除分界。兩段原先採用的版本不同，合併後請重新挑選版本；原始錄音都保留。');});
  action('play',()=>{loop=false;previewEnd=null;$('audio').pause();options.pauseOther();const p=options.player();if(p.getPlayerState()===1)p.pauseVideo();else p.playVideo();render();});
  action('boundary-play',async()=>{loop=false;const t=draft.parts[boundary].start;previewEnd=Math.min(draft.duration,t+3);await seek(Math.max(0,t-3));options.player().playVideo();});
  action('loop',async()=>{loop=!loop;previewEnd=null;render();if(loop){$('audio').pause();await seek(part().start);options.player().playVideo();}else options.player()?.pauseVideo?.();});
  action('record',record);action('stop',()=>stop());action('compose',()=>compose());action('join',()=>compose(true));
  action('use-original',()=>{
    if(!draft||busy()||conflict)return;
    const ref=reference();
    if(ref?.pitchShift&&!ref.hasPreview){status('升降 Key 版本使用原音檔需要已保存的分離音軌，請先補建音軌。');return;}
    const idx=selected+1;
    if(isOriginalSegmentSource(part()?.takeId)){
      change(()=>{part().takeId=null;});
      status(`已取消第 ${idx} 段使用原音檔；可按「錄製第 ${idx} 段」錄音，或在右側挑選已錄版本。`);
    }else{
      change(()=>{part().takeId=ORIGINAL_SEGMENT_SOURCE;});
      status(`第 ${idx} 段已改用原音檔（含配樂、原唱與和音，免錄音）；若改按「錄製第 ${idx} 段」錄完保存會自動覆蓋成你的錄音。`);
    }
  });
  action('listen-selected',listenTake);
  action('delete-selected',deleteTake);
  action('delete-song-takes',deleteSongTakes);
  for(const id of ['manual','voice-level','backing-level'])$(id).oninput=()=>{
    if(busy()||conflict)return;
    options.recording.setBalanceSettings({manual:$('manual').checked,voice:Number($('voice-level').value),backing:Number($('backing-level').value)});
  };
  window.addEventListener('recording-balance-changed',()=>{
    takePreview.update();trialPreview.update();
    if(trial){
      if(trial.saved){trial.meta={...trial.meta,id:crypto.randomUUID(),created:Date.now()};trial.saved=false;}
      trial.meta.balance=options.recording.balanceSettings();trial.dirty=true;
    }
    render();if(enabled)status(takeSourceId&&takeMode==='voice'?'音量已記住。純人聲原檔試聽不套用音量，請選「人聲＋伴樂／和音」邊聽邊調整。':'音量已記住；試聽會先完成整段混音，再接續目前位置播放。滿意後可保存最新音量到錄音後處理。');
  });
  for(const id of takeModeIds)$(id).onchange=()=>{takeMode=$(id).value==='voice'?'voice':'mix';clearTakePreview();render();status(`已切換為${takeModeLabel()}，請按「試聽本段錄音」。`);};
  for(const id of guideModeIds)$(id).onchange=()=>{const v=$(id).value;guideMode=['backing','lead'].includes(v)?v:'original';render();status(`下次分段錄音用「${guideModeLabel(guideMode,reference())}」帶唱。`);};
  async function latestTrialMix(){
    if(!trial.dirty)return;
    status('正在將最新試聽音量合成至成品…');
    const mix=wavBlob(await remixRecording(trial.raw,trial.tracks,trial.meta,trial.meta.appliedDelayMs,{edit:trial.meta.postEdit}));
    trial.mix=mix;trial.meta.bytes=mix.size;trial.dirty=false;
  }
  action('export',async()=>{if(!trial||trial.saved||busy())return;work=true;render();options.changed();try{await latestTrialMix();await store.saveRemix(trial.meta,trial.mix,trial.voice);trial.saved=true;await options.recording.refresh(trial.meta.id);window.dispatchEvent(new CustomEvent('karaoke-recording-saved',{detail:{cacheId:reference()?.cacheId}}));status('已存到錄音後處理，已套用最新音量，可繼續後製與 A/B 比較。分段素材仍保留在分段區。');}finally{work=false;render();options.changed();}});
  action('download',async()=>{if(!trial||busy())return;work=true;render();options.changed();try{await latestTrialMix();const url=URL.createObjectURL(trial.mix),a=document.createElement('a');a.href=url;a.download=trial.meta.title.replace(/[\\/:*?"<>|]/g,'_')+`-${trial.meta.mode}-${trial.meta.appliedDelayMs}ms.wav`;a.click();setTimeout(()=>URL.revokeObjectURL(url),60000);}finally{work=false;render();options.changed();}});
  function selectPart(){
    if(busy()||conflict){render();return;}
    const index=visibleSelection();if(index!==null)selectSegmentIndex(index);else{loop=false;render();}
  }
  function selectBoundary(){
    if(busy()||conflict){render();return;}
    const index=visibleBoundary();if(index!==null)selectBoundaryIndex(index);else render();
  }
  $('part').oninput=selectPart;$('part').onchange=selectPart;
  $('boundary').oninput=selectBoundary;$('boundary').onchange=selectBoundary;
  $('name').onchange=()=>change(()=>{const name=$('name').value.trim();part().autoName=!name;part().name=name||`第 ${selected+1} 段`;});$('boundary-time').onchange=()=>change(()=>moveBoundary(draft,boundary,parseSegmentTime($('boundary-time').value)));
  $('take').onchange=()=>change(()=>{part().takeId=$('take').value||null;});
  $('seek').oninput=()=>{$('position').textContent=fmt(Number($('seek').value));};$('seek').onchange=()=>{options.player()?.seekTo?.(Number($('seek').value),true);};
  for(const id of ['delay','output','allow-gaps'])$(id).onchange=()=>{if(id==='delay')saveDelay();invalidate();render();status('試合設定已變更，請重新試合完整一版。');};
  // [SIGN2MV] the vocal correction starts at the input latency (收音延遲) and follows it until it is
  // changed here; a value changed here is remembered on its own and no longer follows.
  function ownDelay(){try{const v=localStorage.getItem(DELAY_KEY);return v!==null&&Number.isFinite(+v)&&Math.abs(+v)<=2000?String(+v):null;}catch{return null;}}
  function saveDelay(){const v=Math.max(-2000,Math.min(2000,Math.round(+$('delay').value||0)));$('delay').value=String(v);try{localStorage.setItem(DELAY_KEY,String(v));}catch{/* not remembered */}}
  function followLatency(){
    const own=ownDelay(),latency=document.getElementById('offset')?.value,next=own??(latency!==undefined&&Number.isFinite(+latency)?String(+latency):null);
    if(next===null||$('delay').value===next)return;
    $('delay').value=next;if(trial||takeURL)invalidate();
  }
  followLatency();
  for(const type of ['input','change'])document.getElementById('offset')?.addEventListener(type,()=>{followLatency();render();});
  $('audio').onplay=()=>{loop=false;previewEnd=null;options.player()?.pauseVideo?.();options.pauseOther();};$('audio').onended=()=>{audioEnd=null;};$('audio').ontimeupdate=()=>{if(audioEnd!==null&&$('audio').currentTime>=audioEnd){$('audio').pause();audioEnd=null;}};
  $('take-audio').onplay=()=>{
    if(busy()||!enabled){clearTakePreview();return;}
    loop=false;previewEnd=null;options.player()?.pauseVideo?.();options.pauseOther();
    for(const media of document.querySelectorAll('audio,video'))if(media!==$('take-audio'))media.pause();
  };
  document.addEventListener('play',e=>{if(e.target instanceof HTMLMediaElement&&e.target!==$('take-audio')){clearTakePreview();render();}},true);
  window.addEventListener('storage',e=>{if(key&&e.key===storageKey()&&e.newValue!==savedText){conflict=true;render();status('另一分頁已變更草稿，請重新整理後再編輯；現有錄音保留。');}});
  window.addEventListener('segment-capture-stopped',e=>{if(capture?.captureId===e.detail?.captureId)stop(e.detail.error?Error(e.detail.error):null).catch(error=>status(error.message));}); // [SIGN2MV] keep the capture error
  const timer=setInterval(()=>{
    if(!enabled||!draft)return;const t=currentTime(),player=options.player();if(document.activeElement!==$('seek'))$('seek').value=t;$('position').textContent=fmt(t);
    if(capture?.armed&&player?.getPlayerState?.()===1){
      if(t>=capture.end||t<capture.start-.2){stop().catch(e=>status(e.message));return;}
      if(player.getPlaybackRate?.()!==undefined&&player.getPlaybackRate()!==1){stop(Error('分段錄音需使用原速播放。')).catch(e=>status(e.message));return;}
      syncMonitor(capture,t);const p=capture.part;status(t<p.start?`準備起唱 · 還有 ${(p.start-t).toFixed(1)} 秒`:`● ${t>=p.end?'保留尾音':'錄製中'} · ${p.name} · ${fmt(t)}`);
    }else if(!busy()&&player?.getPlayerState?.()===1){if(loop&&t>=part().end)player.seekTo(part().start,true);else if(previewEnd!==null&&t>=previewEnd){player.pauseVideo();previewEnd=null;}}
  },80);
  window.addEventListener('pagehide',()=>{clearInterval(timer);stop();invalidate();takePreview.dispose();trialPreview.dispose();});render();
  return {enabled:()=>enabled,busy,enter,leave,referenceChanged,playerState,stop};
}
