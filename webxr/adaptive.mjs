// Engine-independent frame-pacing governor. Uses XR frame intervals, not GPU timing.
export const TIERS = Object.freeze([
  Object.freeze({name:'Comfort', foveation:0.8, shadows:false, reflections:false, lodBias:1.6, nextSessionScale:0.85}),
  Object.freeze({name:'Balanced', foveation:0.5, shadows:false, reflections:false, lodBias:1.25, nextSessionScale:1}),
  Object.freeze({name:'Detail', foveation:0.3, shadows:true, reflections:false, lodBias:1, nextSessionScale:1.1}),
]);
export class AdaptiveQuality {
  constructor({hz=72, initial=1, onChange=()=>{}, windowMs=2000}={}) {
    if (![72,80,90,120].includes(hz) || !Number.isInteger(initial) || initial<0 || initial>=TIERS.length || !(windowMs>=1000)) throw new RangeError('Invalid governor options');
    Object.assign(this,{hz,tier:initial,onChange,windowMs}); this.reset();
  }
  reset() { this.last=null; this.start=null; this.samples=[]; this.good=0; this.bad=0; this.stats=null; }
  setRate(hz) { if (![72,80,90,120].includes(hz)) throw new RangeError('Unsupported rate'); if(hz!==this.hz){this.hz=hz;this.reset();} }
  sample(timestamp, visible=true) {
    if (!visible || !Number.isFinite(timestamp)) {this.reset(); return null;}
    if (this.last===null || timestamp<=this.last || timestamp-this.last>250) {this.reset();this.last=this.start=timestamp;return null;}
    this.samples.push(timestamp-this.last); this.last=timestamp;
    if(timestamp-this.start<this.windowMs) return null;
    const budget=1000/this.hz, n=this.samples.length, sorted=[...this.samples].sort((a,b)=>a-b);
    const p95=sorted[Math.ceil(n*0.95)-1], missed=sorted.filter(x=>x>budget*1.35).length/n;
    this.stats={p95,missed,observedHz:1000*n/sorted.reduce((a,b)=>a+b,0),targetHz:this.hz,tier:this.tier};
    const bad=missed>0.08 || p95>budget*1.35, good=missed<0.015 && p95<budget*1.1;
    this.bad=bad?this.bad+1:0; this.good=good?this.good+1:0;
    let next=this.tier;
    if(this.bad>=2) next=Math.max(0,next-1);
    else if(this.good>=8) next=Math.min(TIERS.length-1,next+1);
    if(next!==this.tier){this.onChange(TIERS[next],next);this.tier=next;this.good=this.bad=0;}
    this.samples=[];this.start=timestamp;return {...this.stats,tier:this.tier};
  }
}
// Three.js adapter: only scene-owned knobs during session, framebuffer on next entry.
export function threeAdapter(renderer, {applyScene=()=>{}}={}) {
  return {
    prepare(tier){if(renderer.xr.isPresenting) throw new Error('Framebuffer scale requires a new session');renderer.xr.setFramebufferScaleFactor(tier.nextSessionScale);},
    apply(tier){if(typeof renderer.xr.setFoveation==='function')renderer.xr.setFoveation(tier.foveation);applyScene(tier);}
  };
}
export async function requestRate(session, hz) {
  if (!session || typeof session.updateTargetFrameRate!=='function' || !Array.from(session.supportedFrameRates??[]).includes(hz)) return {status:'unsupported',requested:hz};
  try {await session.updateTargetFrameRate(hz);return {status:session.frameRate===hz?'reported':'unconfirmed',requested:hz,reported:session.frameRate};}
  catch(e){return {status:'failed',requested:hz,error:String(e)};}
}
