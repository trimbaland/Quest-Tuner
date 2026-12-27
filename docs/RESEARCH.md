# Research and capability matrix — 2026-12-26

| Capability | Evidence | Implementation status | Physical device evidence |
|---|---|---|---|
| textureWidth/Height | Meta system properties documentation; Quest 3S defaults 1680/1760 | opt-in paired properties; preview and readback | none |
| refreshRate | Meta lists 72/80/90/120 Hz | 72/80/90 only; 120 deferred | none |
| cpuLevel/gpuLevel | Meta documents overriding app levels; dynamic hints differ from integer ADB override | opt-in level 3 trial only; untouched default | none |
| CABC | community reports built-in advanced setting for Quest 3/3S | manual A/B only; no verified control API | none |
| WebXR session refresh | Meta Browser docs, W3C API | capability detection and explicit request (not automatic) | none |
| WebXR foveation | Three XR manager API | adapter invokes setter if present; could be ignored | none |
| WebXR framebuffer scale | Three documents pre-session setter only | pre-session only, deferred tier scale | none |
| adaptive scene effects | local deterministic controller | demo/unit-tested frame intervals, scene callbacks | none |
| per-app profiles/automatic app detection | future on-headset design | not implemented; global ADB overrides only | none |

## Sources
- Meta, [Configure Android System Properties](https://developers.meta.com/vr/documentation/unity/ts-systemproperties/): property names and device defaults. Documentation is not proof of effect on a particular runtime.
- Meta, [CPU and GPU levels](https://developers.meta.com/vr/essentials/cpu-gpu-levels/): dynamic processor performance hints and thermal/power tradeoffs. SDK hint ranges do not establish ADB integer override behavior.
- Meta, [WebXR frame rate](https://developers.meta.com/vr/documentation/web/webxr-frames/) and [performance workflow](https://developers.meta.com/vr/documentation/web/webxr-perf-workflow/): 72 Hz frame budget ~13.89 ms, 90 Hz ~11.11 ms; test CPU/GPU bound conditions.
- Meta, [WebXR performance tools](https://developers.meta.com/vr/documentation/web/webxr-perf-tools/): OVR Metrics Tool and GPU profiling.
- W3C, [WebXR Device API](https://www.w3.org/TR/2026/CRD-webxr-20261204/): supportedFrameRates and updateTargetFrameRate semantics.
- Three.js [WebXRManager](https://threejs.org/docs/pages/WebXRManager.html): framebuffer scaling cannot be changed during an XR session; foveation setter.
- [Community report on CABC](https://www.reddit.com/r/MetaQuestVR/comments/1j6nxgg): weak evidence only; LCD dimming cannot be demonstrated by ordinary screenshots. Check actual settings on firmware.

Standalone ADB commands affect device-wide debug settings, not guaranteed per-app. Browser and native applications may allocate their own eye buffers, choose rates, or ignore overrides. A property echo is only transport-level evidence. Never claim higher render resolution or FPS without actual metrics. Future headset APK should use explicit user-authorized documented transport, local-only, no accessibility scraping, no embedded ADB keys or persistent elevated service. Investigate Android wireless debugging pairing only after desktop validation; don't assume Horizon OS supports autonomous pairing.
