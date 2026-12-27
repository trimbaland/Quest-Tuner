# Society / Places integration

Start with 72 Hz only if the session reports that rate; otherwise use the reported rate and disable the governor on an unsupported/unknown target. Initialize at balanced quality and preconfigure before entering XR. Use the actual renderer version's XR manager. Example:

```js
import {AdaptiveQuality, TIERS, threeAdapter} from './adaptive.mjs';
const adapter = threeAdapter(renderer, {applyScene(tier) {
  // Implement with YOUR optional mesh groups, LODs, real-time shadow and reflection budgets.
  // Never disable baked lighting, interaction colliders, text/UI or accessibility features.
  // Avoid shader recompiles and sudden visual changes: prewarm variants, swap at safe points.
  applyOptionalSceneQuality(tier);
}});
adapter.prepare(TIERS[1]); // BEFORE session start
// After acquiring session, verify session.frameRate before enabling adaptive logic.
const rate = session.frameRate;
if ([72,80,90,120].includes(rate)) {
  const governor = new AdaptiveQuality({hz:rate,onChange:tier=>adapter.apply(tier)});
  adapter.apply(TIERS[1]);
  session.addEventListener('frameratechange',()=> {
    if ([72,80,90,120].includes(session.frameRate)) governor.setRate(session.frameRate);
    else governor.reset();
  });
  renderer.setAnimationLoop((time,frame)=> {
    const knownRate=[72,80,90,120].includes(session.frameRate);
    if(frame && knownRate) governor.sample(time,session.visibilityState==='visible');
    else governor.reset();
    renderer.render(scene,camera);
  });
  // At session end, remove listeners and restore the project's normal render loop.
}
```

The suggested tier's nextSessionScale is advisory; apply only before a subsequent XR session, not while presenting. Foveation support may be absent or a no-op, so measure effective GPU time/visual impact. The governor uses interval misses, cannot distinguish CPU/GPU, and may not see compositor-reprojected frames. Good timing can mean capped FPS, not spare GPU headroom; detail promotion is therefore experimental and requires validation. Keep manual quality control and opt out. For Places, prioritize stable motion in the existing scene; for Society, prioritize baked lightmaps, shadow continuity and text legibility. No project repos modified in v0.1.
