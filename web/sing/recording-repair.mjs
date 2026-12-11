// Offline, opt-in processing of the dry singer only. No clock or length changes.
// Pitch synthesis follows TD-PSOLA: https://praat.org/manual/overlap-add.html
import {hasSpecialFxType,hasAnyPitchShiftFx,hasAnyTextureSpecialFx,hasAnyPcmSpecialFx,specialFxAt,applyTextureFxChannels} from './recording-special-fx.mjs';
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const midi=hz=>69+12*Math.log2(hz/440),frequency=note=>440*2**((note-69)/12);
export const rescueOptions=[
  {id:'harsh',key:'harshHighs',tag:'高音消刺'},
  {id:'peaks',key:'loudPeaks',tag:'爆音壓穩'},
  {id:'weak',key:'weakNotes',tag:'弱音補量'},
  {id:'mud',key:'muddyBoxy',tag:'動態消悶'},
  {id:'plosives',key:'plosives',tag:'消低頻噴麥'},
  {id:'hf-plosives',key:'hfPlosives',tag:'消高頻噴麥'},
  {id:'phlegm',key:'phlegmClean',tag:'去卡痰淨化'},
  {id:'pitch',key:'pitchDrift',tag:'走音微調'},
];
export function repairSettings(value={}){
  const number=(x,d,a,b,label)=>{const v=x===undefined?d:x;if(!Number.isFinite(v)||v<a||v>b)throw Error(`${label}需介於 ${a} 與 ${b}。`);return v;};
  const c=value.cleanup??{},p=value.pitchCorrection??{},r=value.rescue??{};
  const cleanup={noise:number(c.noise,0,0,100,'降噪強度'),deess:number(c.deess,0,0,100,'齒音抑制'),deessHz:number(c.deessHz,6000,3000,10000,'齒音頻率'),breath:number(c.breath,0,0,100,'呼吸聲降低')};
  const pitchCorrection={amount:number(p.amount,0,0,100,'音準修正'),target:p.target??'chromatic',speedMs:number(p.speedMs,120,20,500,'音準修正速度'),preserveVibrato:p.preserveVibrato??true};
  if(!['chromatic','reference'].includes(pitchCorrection.target)||typeof pitchCorrection.preserveVibrato!=='boolean')throw Error('無效的音準修正設定。');
  const rescue=Object.fromEntries(rescueOptions.map(({key})=>{const v=r[key]??false;if(typeof v!=='boolean')throw Error('無效的自動補救開關設定。');return [key,v];}));
  return {cleanup,pitchCorrection,rescue};
}
export function savedRepairSettings(value){
  const {cleanup:c,pitchCorrection:p,rescue:r}=repairSettings(value);
  return {
    ...(c.noise||c.deess||c.breath||c.deessHz!==6000?{cleanup:c}:{}),
    ...(p.amount||p.target!=='chromatic'||p.speedMs!==120||!p.preserveVibrato?{pitchCorrection:p}:{}),
    ...(Object.values(r).some(Boolean)?{rescue:r}:{}),
  };
}
export function repairEnabled(value){const {cleanup:c,pitchCorrection:p,rescue:r}=repairSettings(value);return !!(c.noise||c.deess||c.breath||p.amount||Object.values(r).some(Boolean)||hasAnyPcmSpecialFx(value));}

// In-place radix-2 transform; shared twiddles avoid per-frame trig/allocation.
class FFT{
  constructor(n){this.n=n;this.reverse=new Uint32Array(n);this.cos=new Float64Array(n/2);this.sin=new Float64Array(n/2);const bits=Math.log2(n);for(let i=0;i<n;i++){let x=i,r=0;for(let b=0;b<bits;b++){r=(r<<1)|(x&1);x>>=1;}this.reverse[i]=r;}for(let i=0;i<n/2;i++){this.cos[i]=Math.cos(2*Math.PI*i/n);this.sin[i]=Math.sin(2*Math.PI*i/n);}}
  run(re,im,inverse=false){const n=this.n;for(let i=0;i<n;i++){const j=this.reverse[i];if(j>i){[re[i],re[j]]=[re[j],re[i]];[im[i],im[j]]=[im[j],im[i]];}}for(let size=2;size<=n;size*=2){const half=size/2,step=n/size;for(let base=0;base<n;base+=size)for(let j=0;j<half;j++){const k=j*step,c=this.cos[k],s=this.sin[k]*(inverse?1:-1),b=base+j+half,a=base+j,tr=c*re[b]-s*im[b],ti=s*re[b]+c*im[b];re[b]=re[a]-tr;im[b]=im[a]-ti;re[a]+=tr;im[a]+=ti;}}if(inverse)for(let i=0;i<n;i++){re[i]/=n;im[i]/=n;}}
}
function lowpass(data,rate,hz){
  const w=2*Math.PI*Math.min(hz,rate*.4)/rate,c=Math.cos(w),s=Math.sin(w)/Math.SQRT2,a=1+s,b0=(1-c)/(2*a),b1=(1-c)/a,a1=-2*c/a,a2=(1-s)/a,out=new Float32Array(data.length);
  let x1=0,x2=0,y1=0,y2=0;for(let i=0;i<data.length;i++){const x=data[i],y=b0*x+b1*x1+b0*x2-a1*y1-a2*y2;out[i]=y;x2=x1;x1=x;y2=y1;y1=y;}return out;
}
function highpass(data,rate,hz){
  const w=2*Math.PI*Math.min(hz,rate*.4)/rate,c=Math.cos(w),s=Math.sin(w)/Math.SQRT2,a=1+s,b0=(1+c)/(2*a),b1=-(1+c)/a,a1=-2*c/a,a2=(1-s)/a,out=new Float32Array(data.length);
  let x1=0,x2=0,y1=0,y2=0;for(let i=0;i<data.length;i++){const x=data[i],y=b0*x+b1*x1+b0*x2-a1*y1-a2*y2;out[i]=y;x2=x1;x1=x;y2=y1;y1=y;}return out;
}
function median(values){if(!values.length)return 0;const sorted=Array.from(values).sort((a,b)=>a-b);return sorted[Math.floor(sorted.length/2)];}
function sample(values,position){const i=Math.floor(position),f=position-i;return (values[i]??0)*(1-f)+(values[i+1]??0)*f;}
function dominantChannel(channels){let best=0,energy=-1;for(let c=0;c<channels.length;c++){let sum=0;for(let i=0;i<channels[c].length;i+=32)sum+=channels[c][i]**2;if(sum>energy){energy=sum;best=c;}}return channels[best];}

// FFT autocorrelation + cumulative-normalized difference. Silence/noise is unvoiced.
export function analyzeRepairVoice(channels,rate,progress=()=>{}){
  const raw=dominantChannel(channels),stride=Math.max(1,Math.floor(rate/8000)),analysisRate=rate/stride,filtered=lowpass(raw,rate,3000),mono=new Float32Array(Math.ceil(raw.length/stride));
  for(let i=0;i<mono.length;i++)mono[i]=filtered[i*stride];
  const size=1024,n=2048,hop=Math.round(analysisRate*.02),fft=new FFT(n),re=new Float64Array(n),im=new Float64Array(n),energy=new Float64Array(size+1),diff=new Float64Array(Math.ceil(analysisRate/65)+2),frames=[];
  const bandLow=lowpass(raw,rate,1000),bandHigh=lowpass(raw,rate,5000);
  for(let center=0;center<mono.length;center+=hop){
    re.fill(0);im.fill(0);let mean=0;const start=center-size/2;for(let i=0;i<size;i++){const x=mono[start+i]??0;re[i]=x;mean+=x;}mean/=size;
    energy[0]=0;for(let i=0;i<size;i++){re[i]-=mean;energy[i+1]=energy[i]+re[i]**2;}
    const rms=Math.sqrt(energy[size]/size);let hz=null,confidence=0;
    if(rms>.002){fft.run(re,im);for(let i=0;i<n;i++){re[i]=re[i]**2+im[i]**2;im[i]=0;}fft.run(re,im,true);
      let sum=0;const min=Math.max(2,Math.floor(analysisRate/1100)),max=Math.min(diff.length-2,size/2);
      for(let lag=1;lag<=max;lag++){const d=Math.max(0,energy[size-lag]+energy[size]-energy[lag]-2*re[lag]);sum+=d;diff[lag]=sum?d*lag/sum:1;}
      for(let lag=min;lag<max-1;lag++)if(diff[lag]<.24){while(lag+1<max&&diff[lag+1]<diff[lag])lag++;const den=2*(2*diff[lag]-diff[lag-1]-diff[lag+1]),period=lag+(den?(diff[lag+1]-diff[lag-1])/den:0);hz=analysisRate/period;confidence=1-diff[lag];break;}
    }
    const at=center*stride,half=Math.round(rate*.01);let total=0,mid=0,high=0,count=0;
    for(let i=Math.max(0,at-half);i<Math.min(raw.length,at+half);i++){total+=raw[i]**2;mid+=(bandHigh[i]-bandLow[i])**2;high+=(raw[i]-bandHigh[i])**2;count++;}
    const localRms=Math.sqrt(total/Math.max(1,count));if(localRms<.002){hz=null;confidence=0;}
    frames.push({time:at/rate,hz,confidence,rms:localRms,mid:mid/Math.max(total,1e-20),high:high/Math.max(total,1e-20)});
    if(frames.length%250===0)progress('分析人聲',Math.round(at/raw.length*100));
  }
  return {frames,hop:hop*stride/rate};
}
function optionalReferenceNote(meta,offset,shift,actual){
  const ref=meta.post?.reference;if(!Array.isArray(ref?.frames)||!Number.isFinite(ref.step)||ref.step<=0)return null;
  const outputTime=offset-shift,segment=meta.post.segments?.find(s=>outputTime>=s.offset&&outputTime<s.offset+s.duration);if(!segment)return null;
  const time=segment.songTime+outputTime-segment.offset;
  if((ref.masks??[]).some(r=>time>=r.start&&time<r.end))return null;
  const hz=ref.frames[Math.round(time/ref.step)];if(!Number.isFinite(hz)||hz<=0)return null;
  const note=midi(hz);return note+12*Math.round((actual-note)/12);
}
function referenceNote(meta,offset,shift,actual){
  const ref=meta.post?.reference;if(!Array.isArray(ref?.frames)||!Number.isFinite(ref.step)||ref.step<=0)throw Error('這筆錄音沒有原唱音高基準，請改選「最近半音」。');
  return optionalReferenceNote(meta,offset,shift,actual);
}
function buildNoteCenteredPlan(analysis,{amount=100,target='auto',speedMs=120,preserveVibrato=true,deadzoneCt=0,pullScale=1,skipMask=null},meta={},shift=0){
  const {frames,hop}=analysis,n=frames.length,curve=new Float32Array(n),active=new Uint8Array(n);
  if(!n||!amount)return {curve,active};
  const bridged=bridgedHzTrack(frames);
  const rawHz=bridged.map((h,i)=>(h&&(!frames[i].hz||frames[i].confidence>=.72)&&!(skipMask?.[i]))?h:null);
  const ref=meta?.post?.reference,hasRef=Array.isArray(ref?.frames)&&Number.isFinite(ref.step)&&ref.step>0;
  const useRef=target==='reference'||(target==='auto'&&hasRef);
  const notes=[];
  let i=0;
  while(i<n){
    if(!rawHz[i]){i++;continue;}
    const s=i;
    let center=midi(rawHz[i]);
    let prevRefSemi=useRef?(()=>{const rm=optionalReferenceNote(meta,frames[i].time,shift,center);return rm!==null?Math.round(rm):null;})():null;
    i++;
    while(i<n&&rawHz[i]){
      const cur=midi(rawHz[i]);
      const curRefSemi=useRef?(()=>{const rm=optionalReferenceNote(meta,frames[i].time,shift,cur);return rm!==null?Math.round(rm):null;})():null;
      const diff=Math.abs(cur-center);
      const nextDiff=rawHz[i+1]?Math.abs(midi(rawHz[i+1])-center):diff;
      const refStep=prevRefSemi!==null&&curRefSemi!==null&&Math.abs(curRefSemi-prevRefSemi)>=1;
      if(diff>1.15||(diff>.72&&nextDiff>.65)||(refStep&&i-s>=3))break;
      center+=(cur-center)*.25;
      if(curRefSemi!==null)prevRefSemi=curRefSemi;
      i++;
    }
    notes.push({s,e:i});
  }
  const rawCurve=new Float32Array(n);
  for(const seg of notes){
    const segMidis=[];
    for(let k=seg.s;k<seg.e;k++)segMidis.push(midi(rawHz[k]));
    const noteCenter=median(segMidis);
    let wanted=null,maxPull=65;
    if(useRef){
      const refVals=[];
      for(let k=seg.s;k<seg.e;k++){
        const rm=optionalReferenceNote(meta,frames[k].time,shift,noteCenter);
        if(rm!==null)refVals.push(rm);
      }
      if(refVals.length>=Math.max(2,Math.floor((seg.e-seg.s)*.35))){
        wanted=median(refVals);
        maxPull=200;
      }else if(target==='auto'){
        wanted=Math.round(noteCenter);
        maxPull=65;
      }
    }else{
      wanted=Math.round(noteCenter);
      maxPull=65;
    }
    if(wanted===null)continue;
    const diffCt=(wanted-noteCenter)*100;
    if(Math.abs(diffCt)>maxPull)continue;
    if(deadzoneCt>0){
      if(Math.abs(diffCt)>deadzoneCt){
        const offset=Math.sign(diffCt)*(Math.abs(diffCt)-deadzoneCt*.45)*pullScale;
        for(let k=seg.s;k<seg.e;k++)rawCurve[k]=offset;
      }
    }else if(preserveVibrato){
      const offset=diffCt*amount/100;
      for(let k=seg.s;k<seg.e;k++)rawCurve[k]=offset;
    }else{
      for(let k=seg.s;k<seg.e;k++){
        const fDiff=clamp((wanted-midi(rawHz[k]))*100,-maxPull,maxPull);
        rawCurve[k]=fDiff*amount/100;
      }
    }
  }
  const tau=clamp((speedMs/1000)*.35,.015,.08),alpha=1-Math.exp(-hop/tau);
  let p=0;
  while(p<n){
    if(!rawHz[p]){p++;continue;}
    const rs=p;let maxAbs=0;
    while(p<n&&rawHz[p]){maxAbs=Math.max(maxAbs,Math.abs(rawCurve[p]));p++;}
    const re=p;
    if(maxAbs<=2)continue;
    const fwd=new Float32Array(re-rs);
    fwd[0]=rawCurve[rs];
    for(let k=1;k<fwd.length;k++)fwd[k]=fwd[k-1]+(rawCurve[rs+k]-fwd[k-1])*alpha;
    let bwd=fwd[fwd.length-1];
    curve[re-1]=bwd;active[re-1]=1;
    for(let k=fwd.length-2;k>=0;k--){
      bwd+=(fwd[k]-bwd)*alpha;
      curve[rs+k]=bwd;active[rs+k]=1;
    }
  }
  return {curve,active};
}
export function correctionCurve(analysis,settings,meta={},shift=0){
  if(settings.amount&&settings.target==='reference')referenceNote(meta,0,shift,69);
  return buildNoteCenteredPlan(analysis,{...settings,deadzoneCt:0},meta,shift).curve;
}
function bridgedHzTrack(frames){
  const hz=frames.map(f=>f.hz);
  for(let i=1;i<frames.length-1;i++){
    if(hz[i]||frames[i].rms<.008)continue;
    let j=i,maxRms=0;
    while(j<frames.length&&!hz[j]&&j-i<5){maxRms=Math.max(maxRms,frames[j].rms);j++;}
    const gap=j-i,okGap=gap<=2||(gap<=4&&maxRms>=.015);
    if(okGap&&j<frames.length&&hz[i-1]&&hz[j]){
      const ratio=hz[j]/hz[i-1];
      if(ratio>.66&&ratio<1.52)for(let k=i;k<j;k++){const frac=(k-(i-1))/(j-(i-1));hz[k]=hz[i-1]*(1-frac)+hz[j]*frac;}
    }
  }
  return hz;
}
function extractPitchMarks(guide,rate,hzTrack,hop,n){
  const marks=[];let at=0,prevAt=-1;
  const corrScore=(cand,expected,period,winHalf,stride)=>{
    let dot=0,e1=0,e2=0;
    for(let j=-winHalf;j<=winHalf;j+=stride){
      const a=prevAt+j,b=cand+j;if(a<0||a>=n||b<0||b>=n)continue;
      const va=guide[a],vb=guide[b];dot+=va*vb;e1+=va*va;e2+=vb*vb;
    }
    const corr=dot/(Math.sqrt(e1*e2)+1e-12),dist=(cand-expected)/period;
    return corr-.08*dist*dist;
  };
  while(at<n){
    const hz=hzTrack[Math.min(hzTrack.length-1,Math.round(at/rate/hop))];
    if(!hz){at+=Math.round(hop*rate);prevAt=-1;continue;}
    const period=rate/hz;let peak;
    if(prevAt<0){
      const lo=Math.max(0,Math.round(at-period*.5)),hi=Math.min(n-1,Math.round(at+period*.5));
      peak=lo;let max=-Infinity;for(let i=lo;i<=hi;i++)if(guide[i]>max){max=guide[i];peak=i;}
    }else{
      const expected=prevAt+period,search=Math.max(2,Math.round(period*.12)),winHalf=Math.max(8,Math.round(period*.45)),stride=Math.max(1,Math.floor(period/32));
      const lo=Math.max(prevAt+Math.round(period*.75),Math.round(expected-search)),hi=Math.min(n-1,Math.round(expected+search));
      let best=-Infinity,coarse=clamp(Math.round(expected),lo,Math.max(lo,hi));
      for(let cand=lo;cand<=hi;cand+=2){const s=corrScore(cand,expected,period,winHalf,stride);if(s>best){best=s;coarse=cand;}}
      peak=coarse;
      for(let cand=Math.max(lo,coarse-1);cand<=Math.min(hi,coarse+1);cand++){if(cand===coarse)continue;const s=corrScore(cand,expected,period,winHalf,stride);if(s>best){best=s;peak=cand;}}
    }
    if(!marks.length||peak>marks.at(-1).at)marks.push({at:peak,period});
    at=peak+period;prevAt=peak;
  }
  return marks;
}
function applyPitchCurve(channels,rate,analysis,curve,progress,label='修正音準',{activeMask=null}={}){
  const {frames,hop}=analysis,n=channels[0].length;
  if(activeMask?!activeMask.some(Boolean):!curve.some(x=>Math.abs(x)>1))return channels;
  const hzTrack=bridgedHzTrack(frames),guide=lowpass(dominantChannel(channels),rate,900),marks=extractPitchMarks(guide,rate,hzTrack,hop,n);
  if(marks.length<3)return channels;
  const out=channels.map(()=>new Float32Array(n)),weights=new Float32Array(n);let cursor=0,position=marks[0].at,grains=0;
  while(position<n){
    while(cursor+1<marks.length&&Math.abs(marks[cursor+1].at-position)<Math.abs(marks[cursor].at-position))cursor++;
    const mark=marks[cursor],fi=position/rate/hop,index=clamp(Math.round(fi),0,frames.length-1),hz=hzTrack[index],cents=sample(curve,fi);
    if(!hz||Math.abs(mark.at-position)>mark.period*2){
      while(cursor<marks.length&&marks[cursor].at<=position)cursor++;
      if(cursor>=marks.length)break;
      position=marks[cursor].at;continue;
    }
    const radius=Math.round(mark.period),center=Math.round(position);
    for(let j=-radius;j<=radius;j++){const dest=center+j,src=mark.at+j;if(dest<0||dest>=n||src<0||src>=n)continue;const w=.5+.5*Math.cos(Math.PI*j/radius);weights[dest]+=w;for(let c=0;c<channels.length;c++)out[c][dest]+=channels[c][src]*w;}
    position+=!activeMask&&Math.abs(cents)<1.5?mark.period+(mark.at-position)*.25:rate/frequency(midi(hz)+cents/100);
    if(++grains%20000===0)progress(label,Math.round(position/n*100));
  }
  const half=Math.max(8,Math.round(rate*(activeMask?.004:.0075))),fadeLen=half*2,winLen=half*2+1;
  const valid=new Uint8Array(n),runFwd=new Int32Array(n),eroded=new Uint8Array(n),pref=new Int32Array(n+1);
  for(let i=0;i<n;i++){
    const v=weights[i]>.3&&(activeMask?activeMask[clamp(Math.round(i/rate/hop),0,frames.length-1)]:Math.abs(sample(curve,i/rate/hop))>1.5)?1:0;
    valid[i]=v;runFwd[i]=v?(i?runFwd[i-1]+1:1):0;
  }
  for(let i=n-1,bwd=0;i>=0;i--){
    bwd=valid[i]?bwd+1:0;
    eroded[i]=runFwd[i]>fadeLen&&bwd>fadeLen?1:0;
  }
  for(let i=0;i<n;i++)pref[i+1]=pref[i]+eroded[i];
  for(let i=0;i<n;i++){
    const avg=(pref[Math.min(n,i+half+1)]-pref[Math.max(0,i-half)])/winLen;
    const s=avg>0?.5-.5*Math.cos(Math.PI*avg):0;
    for(let c=0;c<out.length;c++)out[c][i]=s>0?channels[c][i]*(1-s)+(out[c][i]/weights[i])*s:channels[c][i];
  }
  return out;
}
function correctPitch(channels,rate,analysis,settings,meta,shift,progress){
  if(settings.amount&&settings.target==='reference')referenceNote(meta,0,shift,69);
  const plan=buildNoteCenteredPlan(analysis,{...settings,deadzoneCt:0},meta,shift);
  return applyPitchCurve(channels,rate,analysis,plan.curve,progress,'修正音準',{activeMask:plan.active});
}
function rescuePitchPlan(analysis,meta={},shift=0,recipe={}){
  const skipMask=analysis.frames.map(f=>specialFxAt(recipe,f.time-shift).type==='autotune');
  return buildNoteCenteredPlan(analysis,{amount:100,target:'auto',speedMs:100,preserveVibrato:true,deadzoneCt:18,pullScale:.85,skipMask},meta,shift);
}
export function rescuePitchCurve(analysis,meta={},shift=0,recipe={}){
  return rescuePitchPlan(analysis,meta,shift,recipe).curve;
}
function autotuneRefNote(meta,offset,shift,actual){
  const ref=meta?.post?.reference;
  if(!Array.isArray(ref?.frames)||!Number.isFinite(ref.step)||ref.step<=0)return null;
  const outputTime=offset-shift,segment=meta.post.segments?.find(s=>outputTime>=s.offset&&outputTime<s.offset+s.duration);
  if(!segment)return null;
  const time=segment.songTime+outputTime-segment.offset;
  if((ref.masks??[]).some(r=>time>=r.start&&time<r.end))return null;
  const hz=ref.frames[Math.round(time/ref.step)];
  if(!Number.isFinite(hz)||hz<=0)return null;
  const rn=Math.round(midi(hz));
  return rn+12*Math.round((actual-rn)/12);
}
function autotunePitchPlan(analysis,recipe,shift=0,meta={}){
  const {frames,hop}=analysis,hzTrack=bridgedHzTrack(frames),curve=new Float32Array(frames.length),active=new Uint8Array(frames.length);
  let base=null,note=null,holdFrames=0,correction=0,unvoicedRun=0;
  for(let i=0;i<frames.length;i++){
    const f=frames[i],hz=hzTrack[i],fx=specialFxAt(recipe,f.time-shift);
    if(fx.type!=='autotune'||fx.amount<=0||!hz||(f.hz&&f.confidence<.72)){
      unvoicedRun++;
      if(unvoicedRun<=2&&note!==null&&fx.type==='autotune'&&fx.amount>0){
        correction*=Math.exp(-hop/.03);curve[i]=correction;active[i]=1;
      }else{
        base=null;note=null;holdFrames=0;correction=0;
      }
      continue;
    }
    unvoicedRun=0;active[i]=1;
    const actual=midi(hz);
    if(base===null||Math.abs(actual-base)>1.2)base=actual;
    else base+=(actual-base)*(1-Math.exp(-hop/.095));
    const refTarget=autotuneRefNote(meta,f.time,shift,base);
    const candidate=refTarget!==null&&Math.abs(refTarget-base)<=.85?refTarget:Math.round(base);
    if(note===null){note=candidate;holdFrames=1;}
    else if(candidate!==note&&((Math.abs(base-note)>.68&&holdFrames>=3)||Math.abs(base-note)>1.15)){note=candidate;holdFrames=1;}
    else holdFrames++;
    const difference=clamp((note-actual)*100,-100,100);
    const a=fx.amount/100,speedSec=.055-.038*a,pull=.25+.75*a;
    const desired=difference*pull;
    correction+=(desired-correction)*(1-Math.exp(-hop/speedSec));
    curve[i]=correction;
  }
  return {curve,active};
}
export function autotuneCorrectionCurve(analysis,recipe,shift=0,meta={}){return autotunePitchPlan(analysis,recipe,shift,meta).curve;}
const pitchShiftFxConfigs={
  demon:{cents:-1200,mode:'replace'},
  chipmunk:{cents:1200,mode:'replace'},
  deep:{cents:-1200,mode:'layer',filter:{type:'lowpass',hz:420},wetGain:.42,dryDuck:0},
  harmony_fifth:{cents:700,mode:'layer',filter:{type:'highpass',hz:220},wetGain:.56,dryDuck:.12},
  angel:{cents:1200,mode:'layer',filter:{type:'highpass',hz:320},wetGain:.50,dryDuck:.10},
};
function applyPitchShiftFxChannels(channels,rate,analysis,recipe,shift=0,progress=()=>{}){
  const {frames,hop}=analysis,n=channels[0]?.length??0;
  if(!n||!frames.length)return channels;
  const hzTrack=bridgedHzTrack(frames),guide=lowpass(dominantChannel(channels),rate,900),marks=extractPitchMarks(guide,rate,hzTrack,hop,n);
  if(marks.length<3)return channels;
  const half=Math.max(8,Math.round(rate*.004)),fadeLen=half*2,winLen=half*2+1;
  for(const [fxType,cfg] of Object.entries(pitchShiftFxConfigs)){
    if(!hasSpecialFxType(recipe,fxType))continue;
    const active=new Uint8Array(frames.length),amtTrack=new Float32Array(frames.length);
    for(let i=0;i<frames.length;i++){
      const f=frames[i],fx=specialFxAt(recipe,f.time-shift);
      if(fx.type===fxType&&fx.amount>0&&hzTrack[i]&&(!f.hz||f.confidence>=.70)){active[i]=1;amtTrack[i]=fx.amount/100;}
    }
    if(!active.some(Boolean))continue;
    const out=channels.map(()=>new Float32Array(n)),weights=new Float32Array(n),covered=new Uint8Array(n);
    let cursor=0,position=marks[0].at,grains=0;
    while(position<n){
      while(cursor+1<marks.length&&Math.abs(marks[cursor+1].at-position)<Math.abs(marks[cursor].at-position))cursor++;
      const mark=marks[cursor],fi=position/rate/hop,index=clamp(Math.round(fi),0,frames.length-1),hz=hzTrack[index];
      if(!hz||Math.abs(mark.at-position)>mark.period*2){
        while(cursor<marks.length&&marks[cursor].at<=position)cursor++;
        if(cursor>=marks.length)break;
        position=marks[cursor].at;continue;
      }
      const synthPeriod=rate/frequency(midi(hz)+cfg.cents/100);
      const radius=Math.max(8,Math.round(Math.min(mark.period,synthPeriod)));
      const center=Math.round(position);
      const energyGain=synthPeriod>mark.period?Math.min(1.42,Math.sqrt(synthPeriod/mark.period)):1;
      for(let j=-radius;j<=radius;j++){
        const dest=center+j,src=mark.at+j;if(dest<0||dest>=n||src<0||src>=n)continue;
        const w=.5+.5*Math.cos(Math.PI*j/radius);weights[dest]+=w;
        for(let c=0;c<channels.length;c++)out[c][dest]+=channels[c][src]*(w*energyGain);
      }
      const covLo=Math.max(0,center-Math.ceil(synthPeriod*.55)),covHi=Math.min(n-1,center+Math.ceil(synthPeriod*.55));
      for(let d=covLo;d<=covHi;d++)covered[d]=1;
      position+=synthPeriod;
      if(++grains%20000===0)progress('人聲創意變調處理',Math.round(position/n*100));
    }
    let shifted=out.map(chOut=>{
      const buf=new Float32Array(n);
      for(let i=0;i<n;i++)buf[i]=covered[i]?chOut[i]/Math.max(1,weights[i]):0;
      return buf;
    });
    if(cfg.filter?.type==='lowpass')shifted=shifted.map(ch=>lowpass(ch,rate,cfg.filter.hz));
    else if(cfg.filter?.type==='highpass')shifted=shifted.map(ch=>highpass(ch,rate,cfg.filter.hz));
    const valid=new Uint8Array(n),runFwd=new Int32Array(n),eroded=new Uint8Array(n),pref=new Int32Array(n+1);
    for(let i=0;i<n;i++){
      const v=covered[i]&&active[clamp(Math.round(i/rate/hop),0,frames.length-1)]?1:0;
      valid[i]=v;runFwd[i]=v?(i?runFwd[i-1]+1:1):0;
    }
    for(let i=n-1,bwd=0;i>=0;i--){
      bwd=valid[i]?bwd+1:0;
      eroded[i]=runFwd[i]>fadeLen&&bwd>fadeLen?1:0;
    }
    for(let i=0;i<n;i++)pref[i+1]=pref[i]+eroded[i];
    const result=channels.map(()=>new Float32Array(n));
    for(let i=0;i<n;i++){
      const avg=(pref[Math.min(n,i+half+1)]-pref[Math.max(0,i-half)])/winLen;
      const s=avg>0?.5-.5*Math.cos(Math.PI*avg):0;
      if(s<=0){for(let c=0;c<result.length;c++)result[c][i]=channels[c][i];continue;}
      const a=sample(amtTrack,Math.min(frames.length-1,i/rate/hop));
      const wet=cfg.mode==='replace'?Math.min(1,a*1.25)*s:cfg.wetGain*a*s;
      const dry=cfg.mode==='replace'?1-Math.min(1,a*1.15)*s:1-cfg.dryDuck*a*s;
      for(let c=0;c<result.length;c++)result[c][i]=channels[c][i]*dry+shifted[c][i]*wet;
    }
    channels=result;
  }
  return channels;
}
function breathCurve(analysis,amount){
  const {frames,hop}=analysis,curve=new Float32Array(frames.length).fill(1),typical=median(frames.filter(f=>f.hz).map(f=>f.rms));
  if(!typical)return curve;
  for(let i=0;i<frames.length;){if(frames[i].hz||frames[i].rms<.002){i++;continue;}const start=i;while(i<frames.length&&!frames[i].hz&&frames[i].rms>=.002)i++;const end=i,duration=(end-start)*hop,part=frames.slice(start,end),nearby=frames.slice(Math.max(0,start-Math.ceil(.35/hop)),Math.min(frames.length,end+Math.ceil(.35/hop))).some(f=>f.hz);
    if(duration<.08||duration>.9||!nearby||median(part.map(f=>f.rms))>typical*1.5||median(part.map(f=>f.mid))<.35||median(part.map(f=>f.high))>.8)continue;
    const gain=10**(-18*amount/100/20);for(let j=start;j<end;j++)curve[j]=gain;
  }
  return curve;
}
function reduceBreaths(channels,rate,analysis,amount){
  const curve=breathCurve(analysis,amount),out=channels.map(()=>new Float32Array(channels[0].length));let gain=1;
  for(let i=0;i<out[0].length;i++){const target=sample(curve,Math.min(curve.length-1,i/rate/analysis.hop)),tau=target<gain?.015:.07;gain+=(target-gain)*(1-Math.exp(-1/(rate*tau)));for(let c=0;c<out.length;c++)out[c][i]=channels[c][i]*gain;}return out;
}
function spectralCleanup(channels,rate,analysis,settings,rescue,progress){
  const n=2048,hop=512,bins=n/2+1,fft=new FFT(n),win=Float64Array.from({length:n},(_,i)=>Math.sin(Math.PI*(i+.5)/n)),re=channels.map(()=>new Float64Array(n)),im=channels.map(()=>new Float64Array(n)),power=new Float64Array(bins),noise=new Float64Array(bins),gain=new Float64Array(bins).fill(1),prevGain=new Float64Array(bins).fill(1),prevPostSnr=new Float64Array(bins).fill(1),cleanBuf=new Float64Array(bins),length=channels[0].length;
  const anyRescueSpectral=!!(rescue.harshHighs||rescue.muddyBoxy||rescue.plosives||rescue.hfPlosives||rescue.phlegmClean);
  const frameAt=center=>{power.fill(0);for(let c=0;c<channels.length;c++){im[c].fill(0);for(let j=0;j<n;j++)re[c][j]=(channels[c][center+j-n/2]??0)*win[j];fft.run(re[c],im[c]);for(let k=0;k<bins;k++)power[k]+=(re[c][k]**2+im[c][k]**2)/channels.length;}};
  const voicedFrames=analysis.frames.filter(f=>f.hz&&f.confidence>=.65&&f.rms>.003);
  const activeFrames=voicedFrames.length?voicedFrames:analysis.frames.filter(f=>f.rms>.003);
  const voiceLevel=median(activeFrames.map(f=>f.rms));
  // Ignore digital-silence frames (e.g. muted gaps / start preroll) so they never collapse noise floor to 0.
  let pool=analysis.frames.filter(f=>!f.hz&&f.rms>3e-4&&(!voiceLevel||f.rms<voiceLevel*.35));
  if(!pool.length)pool=analysis.frames.filter(f=>!f.hz&&f.rms>3e-5&&(!voiceLevel||f.rms<voiceLevel*.35));
  pool.sort((a,b)=>a.rms-b.rms);
  const lo=Math.floor(pool.length*.2),hi=Math.max(lo+1,Math.ceil(pool.length*.7)),bandPool=pool.slice(lo,hi);
  const maxSamples=96,stride=Math.max(1,Math.floor(bandPool.length/maxSamples));
  const candidates=[];for(let i=0;i<bandPool.length&&candidates.length<maxSamples;i+=stride)candidates.push(bandPool[i]);
  if(!candidates.length&&!settings.deess&&!anyRescueSpectral)return {channels,noiseLearned:false};
  if(settings.noise&&candidates.length){
    const perBin=Array.from({length:bins},()=>[]);
    for(const f of candidates){frameAt(Math.round(f.time*rate));for(let k=0;k<bins;k++)perBin[k].push(power[k]);}
    for(let k=0;k<bins;k++)noise[k]=median(perBin[k]);
  }
  const binHz=rate/n,dt=hop/rate;
  const clampBin=hz=>clamp(Math.round(hz/binHz),1,bins-1);
  const bodyMin=Math.max(1,Math.floor(150/binHz)),bodyMax=Math.min(bins-1,Math.ceil(3000/binHz));
  const deessHz=Math.min(settings.deessHz,rate*.42);
  const sibMin=Math.max(1,Math.floor(deessHz*.65/binHz)),sibMax=Math.min(bins-1,Math.ceil(Math.min(12000,rate*.44)/binHz));
  const lowMidMin=clampBin(150),lowMidMax=clampBin(1600),harshMin=clampBin(2200),harshMax=clampBin(5200);
  const chestMin=clampBin(150),chestMax=clampBin(750),sqMin=clampBin(1000),sqMax=clampBin(2100);
  const sqTaperMin=clampBin(850),sqFlatMin=clampBin(1150),sqFlatMax=clampBin(2050),sqTaperMax=clampBin(2250);
  const harshTaperMin=clampBin(2000),harshTaperMax=clampBin(5600);
  const mudMin=clampBin(200),mudMax=clampBin(520),mudTaperMin=clampBin(180),mudTaperMax=clampBin(560),clearMin=clampBin(600),clearMax=clampBin(3600);
  const subMin=Math.max(1,Math.floor(20/binHz)),subMax=clampBin(135),popTaperLo=clampBin(120),popTaperHi=clampBin(175),midPopMin=clampBin(250),midPopMax=clampBin(2500);
  const voBodyMin=clampBin(150),voBodyMax=clampBin(1800),hfPopTaperLo=clampBin(2000),hfPopTaperHi=clampBin(2500),hfPopMax=clampBin(Math.min(12000,rate*.44));
  const phlegmHzTrack=rescue.phlegmClean?bridgedHzTrack(analysis.frames):null;
  const phlegmGain=rescue.phlegmClean?new Float32Array(bins).fill(1):null;
  const phlegmRaw=rescue.phlegmClean?new Float32Array(bins):null;
  const phlegmMinBin=clampBin(50),phlegmMaxBin=clampBin(Math.min(5600,rate*.44));
  const raspMinHz=1050,raspMaxHz=Math.min(5200,rate*.42),highFricMin=clampBin(5500);

  let baseHarshRatio=.28,baseSqueezeRatio=.35;
  const medianHz=voicedFrames.length?median(voicedFrames.map(f=>f.hz)):0;
  if(rescue.harshHighs&&activeFrames.length){
    const ratios=[],sqRatios=[],hStep=Math.max(1,Math.floor(activeFrames.length/64));
    for(let i=0;i<activeFrames.length&&ratios.length<64;i+=hStep){
      frameAt(Math.round(activeFrames[i].time*rate));
      let lm=0,hp=0,ch=0,sq=0;
      for(let k=lowMidMin;k<=lowMidMax;k++)lm+=power[k];
      for(let k=harshMin;k<=harshMax;k++)hp+=power[k];
      for(let k=chestMin;k<=chestMax;k++)ch+=power[k];
      for(let k=sqMin;k<=sqMax;k++)sq+=power[k];
      if(lm>1e-12)ratios.push(Math.sqrt(hp)/Math.sqrt(lm));
      if(ch>1e-12)sqRatios.push(Math.sqrt(sq)/Math.sqrt(ch));
    }
    if(ratios.length)baseHarshRatio=clamp(median(ratios),.14,.55);
    if(sqRatios.length)baseSqueezeRatio=clamp(median(sqRatios),.16,.75);
  }

  const out=channels.map(()=>new Float32Array(length)),weights=new Float32Array(length),floor=10**(-22*settings.noise/100/20),overSub=1+1.4*(settings.noise/100);
  const harshGain=new Float32Array(bins).fill(1),harshRaw=new Float32Array(bins),harshSmoothed=new Float32Array(bins);
  const totalFrames=Math.ceil((length+n/2)/hop),strainCurve=rescue.harshHighs?new Float32Array(totalFrames):null;
  let highGain=1,mudGain=1,popGain=1,hfPopGain=1,warmGain=1,squeezeGain=1,strainEnv=0,count=0;
  for(let center=0;center<length+n/2;center+=hop){
    frameAt(center);let total=0,bodyPow=0,sibPow=0,lmPow=0,hpPow=0,chPow=0,sqPow=0,mudPow=0,clearPow=0,subPow=0,midPopPow=0,voBodyPow=0,hfPopPow=0;
    for(let k=1;k<bins;k++){
      const pk=power[k];total+=pk;
      if(k>=bodyMin&&k<=bodyMax)bodyPow+=pk;
      if(k>=sibMin&&k<=sibMax)sibPow+=pk;
      if(k>=lowMidMin&&k<=lowMidMax)lmPow+=pk;
      if(k>=harshMin&&k<=harshMax)hpPow+=pk;
      if(k>=chestMin&&k<=chestMax)chPow+=pk;
      if(k>=sqMin&&k<=sqMax)sqPow+=pk;
      if(k>=mudMin&&k<=mudMax)mudPow+=pk;
      if(k>=clearMin&&k<=clearMax)clearPow+=pk;
      if(k>=subMin&&k<=subMax)subPow+=pk;
      if(k>=midPopMin&&k<=midPopMax)midPopPow+=pk;
      if(k>=voBodyMin&&k<=voBodyMax)voBodyPow+=pk;
      if(k>=hfPopTaperHi&&k<=hfPopMax)hfPopPow+=pk;
    }
    const frameRms=Math.sqrt(4*total/(n*n));
    const sibRatio=Math.sqrt(sibPow)/Math.max(Math.sqrt(bodyPow),Math.sqrt(total)*.12,1e-3);
    const activity=sibPow>1e-4&&settings.deess?clamp((sibRatio-.14)/.38,0,1):0;
    const target=activity>0?10**(-16*settings.deess/100*activity/20):1;
    highGain+=(target-highGain)*(1-Math.exp(-dt/(target<highGain?.004:.045)));
    if(settings.noise&&candidates.length){
      for(let k=0;k<bins;k++){
        const estimate=(noise[Math.max(0,k-1)]+2*noise[k]+noise[Math.min(bins-1,k+1)])/4;
        const postSnr=power[k]/Math.max(estimate,1e-20);
        const xi=.85*(prevGain[k]**2)*prevPostSnr[k]+.15*Math.max(postSnr-1,0);
        const g=clamp(xi/(xi+overSub),floor,1);
        cleanBuf[k]=g;prevGain[k]=g;prevPostSnr[k]=clamp(postSnr,0,50);
      }
      for(let k=0;k<bins;k++){
        const smoothed=.2*cleanBuf[Math.max(0,k-1)]+.6*cleanBuf[k]+.2*cleanBuf[Math.min(bins-1,k+1)];
        gain[k]+=(smoothed-gain[k])*.45;
      }
    }
    const fi=clamp(Math.round(center/rate/analysis.hop),0,analysis.frames.length-1);
    const af=(rescue.harshHighs||rescue.hfPlosives||rescue.phlegmClean)?analysis.frames[fi]:null;
    if(rescue.harshHighs){
      const highPitchGate=medianHz>0&&af?.hz?clamp((af.hz/medianHz-1.25)/.45,0,1):0;
      const loudGate=voiceLevel>1e-4?clamp((frameRms/voiceLevel-1.15)/.75,0,1):clamp((frameRms-.015)/.06,0,1);
      const highPush=highPitchGate*(voiceLevel>1e-4?clamp((frameRms/voiceLevel-.9)/.65,0,1):.7);
      const pushGate=Math.max(loudGate,highPitchGate*.9);
      const harshRatio=Math.sqrt(hpPow)/Math.max(Math.sqrt(lmPow),Math.sqrt(total)*.15,1e-4);
      const glareExcess=frameRms>.004?clamp((harshRatio-baseHarshRatio*1.15)/Math.max(baseHarshRatio*.7,.15),0,1):0;
      const squeezeRatio=Math.sqrt(sqPow)/Math.max(Math.sqrt(chPow),Math.sqrt(total)*.15,1e-4);
      const squeezeExcess=frameRms>.004?clamp((squeezeRatio-baseSqueezeRatio*1.15)/Math.max(baseSqueezeRatio*.75,.2),0,1):0;
      const pushFloor=Math.max(pushGate,glareExcess>.4?(glareExcess-.4)*.8:0);
      const sqFloor=Math.max(pushGate,squeezeExcess>.4?(squeezeExcess-.4)*.8:0);
      const strainAct=clamp(Math.max(.65*glareExcess*pushFloor+.65*squeezeExcess*sqFloor,highPush*.95),0,1);
      const broadDb=-5.5*Math.max(glareExcess*pushFloor,highPush*.65);
      const resGate=clamp(glareExcess*Math.max(pushGate,glareExcess>.45?.5:0)+highPush*.75,0,1);
      harshRaw.fill(0);
      if(broadDb<-.05||resGate>.02){
        for(let k=harshTaperMin;k<=harshTaperMax;k++){
          const hz=k*binHz;
          const taper=hz<2400?.5-.5*Math.cos(Math.PI*clamp((hz-2000)/400,0,1)):hz>4800?.5+.5*Math.cos(Math.PI*clamp((hz-4800)/800,0,1)):1;
          let peakEx=0;
          if(k>=harshMin&&k<=harshMax){
            let envSum=0,envCnt=0;
            for(let j=Math.max(1,k-12);j<=Math.min(bins-1,k+12);j++)if(Math.abs(j-k)>=3){envSum+=power[j];envCnt++;}
            const envPow=envCnt?envSum/envCnt:power[k];
            const peakDb=10*Math.log10(power[k]/Math.max(envPow,1e-20));
            peakEx=clamp((peakDb-3.5)/7.5,0,1);
          }
          harshRaw[k]=Math.max(-10,(broadDb-6.5*peakEx*resGate)*taper);
        }
      }
      for(let k=harshTaperMin;k<=harshTaperMax;k++){
        const dB=.25*harshRaw[Math.max(0,k-1)]+.5*harshRaw[k]+.25*harshRaw[Math.min(bins-1,k+1)];
        const tg=10**(dB/20),tau=tg<harshGain[k]?.015:.14;
        harshGain[k]+=(tg-harshGain[k])*(1-Math.exp(-dt/tau));
        harshSmoothed[k]=harshGain[k];
      }
      const sqTarget=10**(-4.8*strainAct/20);
      squeezeGain+=(sqTarget-squeezeGain)*(1-Math.exp(-dt/(sqTarget<squeezeGain?.02:.16)));
      const wTarget=10**(1.8*strainAct/20);
      warmGain+=(wTarget-warmGain)*(1-Math.exp(-dt/(wTarget>warmGain?.025:.16)));
      strainEnv+=(strainAct-strainEnv)*(1-Math.exp(-dt/(strainAct>strainEnv?.02:.16)));
      if(count<totalFrames)strainCurve[count]=strainEnv;
    }
    if(rescue.muddyBoxy){
      const mudRatio=Math.sqrt(mudPow)/Math.max(Math.sqrt(clearPow),Math.sqrt(total)*.15,1e-4);
      const mudAct=frameRms>.004?clamp((mudRatio-1.15)/1.1,0,1):0;
      const mTarget=10**(-5.5*mudAct/20);
      mudGain+=(mTarget-mudGain)*(1-Math.exp(-dt/(mTarget<mudGain?.025:.16)));
    }
    if(rescue.plosives){
      const subRatio=Math.sqrt(subPow)/Math.max(Math.sqrt(midPopPow),1e-4);
      const popAct=frameRms>.008?clamp((subRatio-.95)/.9,0,1):0;
      const pTarget=10**(-18*popAct/20);
      popGain+=(pTarget-popGain)*(1-Math.exp(-dt/(pTarget<popGain?.006:.06)));
    }
    if(rescue.hfPlosives){
      const unvoicedGate=!af?.hz?1:clamp((.72-af.confidence)/.28,0,1);
      const hfRatio=Math.sqrt(hfPopPow)/Math.max(Math.sqrt(voBodyPow),Math.sqrt(total)*.12,1e-4);
      const burstGate=Math.max(unvoicedGate,clamp((hfRatio-.8)/.8,0,1));
      const hfAct=frameRms>.006?clamp((hfRatio-.32)/.75,0,1)*burstGate:0;
      const hfTarget=10**(-16*hfAct/20);
      hfPopGain+=(hfTarget-hfPopGain)*(1-Math.exp(-dt/(hfTarget<hfPopGain?.003:.04)));
    }
    if(rescue.phlegmClean){
      phlegmRaw.fill(0);
      let f0=phlegmHzTrack[fi];
      let fricPow=0;
      for(let k=highFricMin;k<bins;k++)fricPow+=power[k];
      const fricGuard=clamp((.42-fricPow/Math.max(total,1e-20))/.22,0,1);
      if(f0&&f0>=75&&f0<=900&&frameRms>.004&&(!af?.hz||af.confidence>=.42)&&fricGuard>.02){
        if(f0<165&&f0*2<=900){
          let oddP=0,evenP=0;
          for(let m=1;m<=6;m++){
            const c=clamp(Math.round(m*f0/binHz),1,bins-1);
            let p=0;
            for(let j=Math.max(1,c-1);j<=Math.min(bins-1,c+1);j++)p+=power[j];
            if(m%2)oddP+=p;else evenP+=p;
          }
          const octaveDrop=medianHz>0&&f0<medianHz*.58&&evenP>oddP*1.15;
          if(evenP>oddP*2.2||octaveDrop)f0*=2;
        }
        let bestF0=f0,bestScore=-1;
        for(let d=-.025;d<=.0251;d+=.005){
          const cand=f0*(1+d);
          let sc=0;
          for(let m=1;m<=6;m++)sc+=power[clamp(Math.round(m*cand/binHz),1,bins-1)]/(1+.15*m);
          if(sc>bestScore){bestScore=sc;bestF0=cand;}
        }
        f0=bestF0;
        const prevF0=phlegmHzTrack[Math.max(0,fi-1)]||f0,nextF0=phlegmHzTrack[Math.min(phlegmHzTrack.length-1,fi+1)]||f0;
        const octSlew=(a,b)=>Math.min(Math.abs(a-b)/Math.max(b,1),Math.abs(a*2-b)/Math.max(b,1),Math.abs(a-b*2)/Math.max(b*2,1));
        const slew=Math.max(octSlew(prevF0,f0),octSlew(nextF0,f0));
        const vibGuard=clamp(1-(slew-.03)/.06,.3,1);
        const combValid=clamp((f0-80)/30,0,1);
        let fundHarmSum=0,fundHarmCnt=0,subHarmSum=0,subHarmCnt=0;
        const subTolBins=Math.max(1,Math.round(.14*f0/binHz));
        for(let m=1;m<=3;m++){
          const c=Math.round(m*f0/binHz);
          for(let j=Math.max(1,c-subTolBins);j<=Math.min(bins-1,c+subTolBins);j++){fundHarmSum+=power[j];fundHarmCnt++;}
        }
        const fundHarmMean=fundHarmCnt?fundHarmSum/fundHarmCnt:0;
        if(.78*f0>55){
          const loB=clampBin(Math.max(50,.35*f0)),hiB=clampBin(.78*f0);
          for(let j=loB;j<=hiB;j++){subHarmSum+=power[j];subHarmCnt++;}
        }
        if(f0>=115){
          for(const mh of [1.5,2.5]){
            const c=Math.round(mh*f0/binHz);
            for(let j=Math.max(1,c-subTolBins);j<=Math.min(bins-1,c+subTolBins);j++){subHarmSum+=power[j];subHarmCnt++;}
          }
        }
        const subHarmMean=subHarmCnt?subHarmSum/subHarmCnt:0;
        const subRatio=subHarmCnt>0&&fundHarmMean>1e-18?Math.sqrt(subHarmMean/fundHarmMean):0;
        const subAct=fricGuard*clamp((subRatio-.14)/.28,0,1);
        let harmPow=0,harmCnt=0,valleyPow=0,valleyCnt=0;
        const rStart=clampBin(Math.max(raspMinHz,2.6*f0)),rEnd=clampBin(raspMaxHz);
        for(let k=rStart;k<=rEnd;k++){
          const hz=k*binHz,distHz=Math.abs(hz-Math.round(hz/f0)*f0);
          const onHarmHz=Math.min(.32*f0,Math.max(1.3*binHz,.16*f0+.012*hz));
          const valMinHz=Math.min(.42*f0,Math.max(1.7*binHz,.26*f0+.012*hz));
          if(distHz<=onHarmHz){harmPow+=power[k];harmCnt++;}
          else if(distHz>=valMinHz){valleyPow+=power[k];valleyCnt++;}
        }
        const raspRatio=valleyCnt&&harmCnt&&harmPow>1e-18?Math.sqrt((valleyPow/valleyCnt)/(harmPow/harmCnt)):0;
        const raspAct=combValid*fricGuard*clamp((raspRatio-.14)/.24,0,1);
        if(subAct>.01||raspAct>.01){
          for(let k=phlegmMinBin;k<=phlegmMaxBin;k++){
            const hz=k*binHz;
            if(hz<.88*f0){
              if(subAct>.01){
                const w=hz<=.72*f0?1:.5+.5*Math.cos(Math.PI*clamp((hz-.72*f0)/Math.max(1,.16*f0),0,1));
                phlegmRaw[k]=-12*subAct*w;
              }
            }else if(combValid>.01&&hz>=1.15*f0){
              const distHz=Math.abs(hz-Math.round(hz/f0)*f0);
              const protHz=Math.min(.36*f0,Math.max(1.3*binHz,.16*f0+.012*hz));
              const fullHz=Math.min(.48*f0,Math.max(protHz+.8*binHz,.32*f0));
              if(distHz>protHz){
                const valleyW=.5-.5*Math.cos(Math.PI*clamp((distHz-protHz)/Math.max(1,fullHz-protHz),0,1));
                const lowDipW=hz<=1150?1:hz<1450?.5+.5*Math.cos(Math.PI*(hz-1150)/300):0;
                const raspBandW=hz<950?0:hz<1250?.5-.5*Math.cos(Math.PI*(hz-950)/300):hz>4800?.5+.5*Math.cos(Math.PI*clamp((hz-4800)/800,0,1)):1;
                const hiGuard=hz>2500?vibGuard:1;
                phlegmRaw[k]=Math.max(-11,(-9.5*subAct*lowDipW-10.5*Math.max(raspAct,subAct*.6)*raspBandW*hiGuard)*combValid*valleyW);
              }
            }
          }
        }
      }
      for(let k=phlegmMinBin;k<=phlegmMaxBin;k++){
        const tg=10**(phlegmRaw[k]/20),tau=tg<phlegmGain[k]?.012:.085;
        phlegmGain[k]+=(tg-phlegmGain[k])*(1-Math.exp(-dt/tau));
      }
    }
    for(let k=0;k<bins;k++){
      const hz=k*binHz;
      const band=settings.deess?clamp((hz-deessHz*.6)/(deessHz*.35),0,1):0;
      let mask=(settings.noise&&candidates.length?gain[k]:1)*(1-band+band*highGain);
      if(rescue.harshHighs){
        if(k>=harshTaperMin&&k<=harshTaperMax)mask*=harshSmoothed[k];
        if(k>=sqTaperMin&&k<=sqTaperMax){
          const w=k<sqFlatMin?.5-.5*Math.cos(Math.PI*(k-sqTaperMin)/Math.max(1,sqFlatMin-sqTaperMin)):k>sqFlatMax?.5+.5*Math.cos(Math.PI*(k-sqFlatMax)/Math.max(1,sqTaperMax-sqFlatMax)):1;
          mask*=1+(squeezeGain-1)*w;
        }
        if(hz>=180&&hz<=380){const bell=.5-.5*Math.cos(2*Math.PI*(hz-180)/200);mask*=1+(warmGain-1)*bell;}
      }
      if(rescue.muddyBoxy&&k>=mudTaperMin&&k<=mudTaperMax){
        const bell=.5-.5*Math.cos(2*Math.PI*(k-mudTaperMin)/Math.max(1,mudTaperMax-mudTaperMin));
        mask*=1+(mudGain-1)*bell;
      }
      if(rescue.plosives&&k<=popTaperHi){
        const w=k<=popTaperLo?1:.5+.5*Math.cos(Math.PI*(k-popTaperLo)/Math.max(1,popTaperHi-popTaperLo));
        mask*=1+(popGain-1)*w;
      }
      if(rescue.hfPlosives&&k>=hfPopTaperLo){
        const w=k>=hfPopTaperHi?1:.5-.5*Math.cos(Math.PI*(k-hfPopTaperLo)/Math.max(1,hfPopTaperHi-hfPopTaperLo));
        mask*=1+(hfPopGain-1)*w;
      }
      if(rescue.phlegmClean&&k>=phlegmMinBin&&k<=phlegmMaxBin)mask*=phlegmGain[k];
      for(let c=0;c<channels.length;c++){re[c][k]*=mask;im[c][k]*=mask;if(k>0&&k<n/2){re[c][n-k]*=mask;im[c][n-k]*=mask;}}
    }
    for(let c=0;c<channels.length;c++){fft.run(re[c],im[c],true);for(let j=0;j<n;j++){const at=center+j-n/2;if(at<0||at>=length)continue;out[c][at]+=re[c][j]*win[j];if(c===0)weights[at]+=win[j]**2;}}
    if(++count%250===0)progress('人聲頻譜補救',Math.round(Math.min(1,center/length)*100));
  }
  for(const data of out)for(let i=0;i<length;i++)data[i]/=weights[i]||1;
  const finalOut=rescue.harshHighs?applyStrainRelax(out,rate,strainCurve,hop):out;
  return {channels:finalOut,noiseLearned:!!candidates.length};
}
function applyStrainRelax(channels,rate,strainCurve,hop){
  if(!strainCurve?.some(x=>x>.05))return channels;
  const n=channels[0].length,hpA=Math.exp(-2*Math.PI*280/rate),lpA=1-Math.exp(-2*Math.PI*2600/rate);
  const tapMs=[17,29,43,61],tapGains=[.42,-.31,.24,-.17],dLens=tapMs.map(ms=>Math.max(1,Math.round(rate*ms/1000)));
  const maxD=dLens[dLens.length-1]+1;
  return channels.map((src,chIdx)=>{
    const dst=new Float32Array(n),ring=new Float32Array(maxD);
    let hpState=0,prevIn=0,lpState=0,pos=0;
    const sign=chIdx%2?-1:1;
    for(let i=0;i<n;i++){
      const act=sample(strainCurve,Math.min(strainCurve.length-1,i/hop));
      const x=src[i];
      // Band-limited diffuse cushion feeds only on strained moments so clean verses stay 100% dry.
      const excite=x*(.26*act);
      hpState=hpA*(hpState+excite-prevIn);prevIn=excite;
      lpState+=lpA*(hpState-lpState);
      let diffuse=0;
      for(let t=0;t<dLens.length;t++){
        const idx=(pos-dLens[t]+maxD)%maxD;
        diffuse+=ring[idx]*tapGains[t]*(t%2?sign:1);
      }
      ring[pos]=lpState+diffuse*.28;
      pos=(pos+1)%maxD;
      const stepGain=10**(-2.4*act/20);
      dst[i]=x*stepGain+diffuse;
    }
    return dst;
  });
}
function rescueDynamics(channels,rate,analysis,rescue){
  const raw=dominantChannel(channels),half=Math.max(1,Math.round(rate*.01));
  const frameRms=analysis.frames.map(f=>{
    const center=Math.round(f.time*rate);let sum=0,cnt=0;
    for(let i=Math.max(0,center-half);i<Math.min(raw.length,center+half);i++){sum+=raw[i]*raw[i];cnt++;}
    return Math.sqrt(sum/Math.max(1,cnt));
  });
  const voiced=analysis.frames.map((f,i)=>(f.hz&&f.confidence>=.65&&frameRms[i]>.003)?frameRms[i]:0).filter(Boolean);
  const active=voiced.length?voiced:frameRms.filter(x=>x>.003);
  const typical=median(active);
  if(!typical)return channels;
  const curve=new Float32Array(analysis.frames.length).fill(1),thresh=typical*10**(4/20);
  for(let i=0;i<analysis.frames.length;i++){
    const f=analysis.frames[i],r=frameRms[i];let g=1;
    if(rescue.loudPeaks){
      const rPeak=Math.max(r,frameRms[i+1]??0);
      if(rPeak>thresh){const overDb=20*Math.log10(rPeak/thresh);g*=10**(-Math.min(9,overDb*.75)/20);}
    }
    if(rescue.weakNotes&&f.hz&&f.confidence>=.65&&r>typical*.12&&r<typical*.55){
      const underDb=20*Math.log10((typical*.55)/r);
      g*=10**(Math.min(5.5,underDb*.55)/20);
    }
    curve[i]=g;
  }
  const out=channels.map(()=>new Float32Array(channels[0].length));let gain=1;
  for(let i=0;i<out[0].length;i++){
    const target=sample(curve,Math.min(curve.length-1,i/rate/analysis.hop)),tau=target<gain?.015:.14;
    gain+=(target-gain)*(1-Math.exp(-1/(rate*tau)));
    for(let c=0;c<out.length;c++)out[c][i]=channels[c][i]*gain;
  }
  return out;
}
export function repairChannels(channels,rate,value,meta={},shift=0,progress=()=>{}){
  const settings=repairSettings(value);if(!repairEnabled(value))return {channels,noiseLearned:false};
  if(!Array.isArray(channels)||!channels.length||channels.some(x=>!(x instanceof Float32Array)||x.length!==channels[0].length)||!Number.isFinite(rate)||rate<8000||rate>192000)throw Error('無效的人聲音訊。');
  if(channels.some(x=>x.some(v=>!Number.isFinite(v))))throw Error('原始歌聲含有無效取樣，無法處理。');
  if(!channels[0].length)return {channels,noiseLearned:false};
  const anyRescueSpectral=settings.rescue.harshHighs||settings.rescue.muddyBoxy||settings.rescue.plosives||settings.rescue.hfPlosives||settings.rescue.phlegmClean;
  const hasAutotune=hasSpecialFxType(value,'autotune'),hasPitchShiftFx=hasAnyPitchShiftFx(value),hasTextureFx=hasAnyTextureSpecialFx(value);
  const needsAnalysis=!!(settings.cleanup.noise||settings.cleanup.deess||settings.cleanup.breath||settings.pitchCorrection.amount||anyRescueSpectral||settings.rescue.loudPeaks||settings.rescue.weakNotes||settings.rescue.pitchDrift||hasAutotune||hasPitchShiftFx);
  let analysis=null,noiseLearned=false;
  if(needsAnalysis){progress('分析人聲',0);analysis=analyzeRepairVoice(channels,rate,progress);}
  if(settings.cleanup.noise||settings.cleanup.deess||anyRescueSpectral){const result=spectralCleanup(channels,rate,analysis,settings.cleanup,settings.rescue,progress);channels=result.channels;noiseLearned=result.noiseLearned;}
  if(settings.cleanup.breath){progress('降低呼吸聲',0);channels=reduceBreaths(channels,rate,analysis,settings.cleanup.breath);}
  if(settings.pitchCorrection.amount){progress('修正音準',0);if(settings.cleanup.noise)analysis=analyzeRepairVoice(channels,rate,progress);channels=correctPitch(channels,rate,analysis,settings.pitchCorrection,meta,shift,progress);}
  if(settings.rescue.pitchDrift&&!settings.pitchCorrection.amount){progress('走音自動微調修正',0);if(settings.cleanup.noise)analysis=analyzeRepairVoice(channels,rate,progress);const plan=rescuePitchPlan(analysis,meta,shift,value);channels=applyPitchCurve(channels,rate,analysis,plan.curve,progress,'走音自動微調修正',{activeMask:plan.active});}
  if(hasAutotune){progress('電音 Auto-Tune 鎖音',0);if(settings.cleanup.noise||settings.pitchCorrection.amount||settings.rescue.pitchDrift)analysis=analyzeRepairVoice(channels,rate,progress);const plan=autotunePitchPlan(analysis,value,shift,meta);channels=applyPitchCurve(channels,rate,analysis,plan.curve,progress,'電音 Auto-Tune 鎖音',{activeMask:plan.active});}
  if(hasPitchShiftFx){progress('人聲創意變調處理',0);if((settings.cleanup.noise||settings.pitchCorrection.amount||settings.rescue.pitchDrift)&&!hasAutotune)analysis=analyzeRepairVoice(channels,rate,progress);channels=applyPitchShiftFxChannels(channels,rate,analysis,value,shift,progress);}
  if(settings.rescue.loudPeaks||settings.rescue.weakNotes){progress('自動平衡音量瑕疵',0);channels=rescueDynamics(channels,rate,analysis,settings.rescue);}
  if(hasTextureFx){progress(hasSpecialFxType(value,'bitcrusher')?'套用 8-Bit 數位顆粒':'套用復古質感紋理',0);channels=applyTextureFxChannels(channels,rate,value,shift);}
  progress('人聲處理完成',100);return {channels,noiseLearned};
}
