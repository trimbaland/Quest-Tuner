# Hardware release gates

Status: not run. Use Quest 3S with exact firmware, browser version, battery level and scene build recorded. Collect OVR Metrics overlay/CSV if available, actual FPS, app CPU/GPU time, dropped/stale frames, thermal warnings and battery rate. Do not publish private serial/fingerprint in logs. Compare fixed viewpoints/motion routes, repeat three runs per condition and alternate order. Use 2 min warmup, 5 min sampling, then 15 min sustained test for finalists. Test seated and stop immediately for discomfort.

| Case | Expected | Gate |
|---|---|---|
| No headset / unauthorized / multiple | fail without mutations | mandatory |
| Baseline inspect and preview | no writes | mandatory |
| Apply comfort, balanced, detail separately | exact property readback AND measured effective resolution/rate where supported | mandatory |
| Restore originals incl empty | readback match; app re-entry behavior verified | mandatory |
| USB disconnect during apply/restore | journal persists, retry restores | mandatory |
| Kill process during transaction | recover journal, remove stale lock only after process stopped | mandatory |
| Reboot/update | inspect actual properties; never replay stale firmware journal | mandatory |
| WebXR Society + Places, native app | compare measured frame pacing against stock, no claim of cross-app effect until checked | mandatory |
| CABC on/off | compare perceived blacks with same brightness and fixed scene; no screenshot proof | optional |
| CPU/GPU trial | compare actual utilization, thermal/power, rate; stop on warnings | optional |
| Adaptive module stable scene and heavy transition | no visible oscillation, no shader compilation hitch, no dropped-frame regression | mandatory |

Acceptance: stock comparison first; prefer sustained near-target FPS and stable pacing, with p95 app frame time at/below target budget and no sustained missed frames, no thermal warnings, no tracking/UI regression, and verified rollback. Any claimed gain must specify scene, conditions, measured baseline and uncertainty. If performance is worse, discard profile rather than tune around it blindly. Native APK is a later release gate, not required for this desktop experiment.
