# Quest Tuner — v0.2 custom-experience developer preview

**Focus:** Society and Places only. See [shared XR policy and integration plan](docs/EXPERIENCES.md). The desktop ADB tool is retained for controlled experiments; the default strategy is app-owned rendering, not global overrides.

An original PC-side standalone optimizer for Meta Quest 3S, plus a dependency-free WebXR adaptive quality library for VR projects such as Society and Places. No code, artwork or profiles from QGO. **Not a headset APK, not a proven performance boost, and not a production release.**

## Run (Windows or macOS/Linux)

Install Python 3.10+ and Google's official Android Platform Tools (ADB), put `adb` on PATH. Enable developer mode on your own headset using Meta's official instructions, connect via USB and approve the debugging prompt. Do not expose ADB on the internet. This app never enables wireless debugging or grants privileges.

```sh
python desktop.py
```

The desktop interface can inspect, preview, explicitly apply and restore. CLI alternative:

```sh
python tuner.py inspect
python tuner.py apply balanced
python tuner.py apply comfort --commit
python tuner.py restore
```

The `apply` command defaults to preview. `--commit` opts in to global changes; a journal captures original property values before mutation, survives process exit and blocks another apply until restored. `--serial` before the command selects an authorized headset explicitly if multiple are attached. Model and firmware identity are checked. If the reported model is unexpected, stop; don't bypass the check without validation. Disconnects or crashes may leave a journal and a stale lock; inspect the lock file and only remove the lock after confirming no process is ongoing. The journal lives in your home directory, contains device identity and must not be shared. Restore before reboot/update; if firmware changed, do not replay stale values. If restore cannot complete, reconnect and retry, or reboot and check original values; reboot behavior must be confirmed on-device. Empty property restoration means empty value readback, not deletion of Android's property metadata. App restart may be needed. No automatic app restarts, forced closes, thermal overrides, root, or boot persistence.

## Profiles (requests, not measured outcomes)

| Profile | Width × height | Requested Hz | Clocks |
|---|---:|---:|---|
| Comfort | 1512 × 1584 | 72 | untouched |
| Balanced | 1680 × 1760 | 72 | untouched |
| Detail | 1848 × 1936 | 72 | untouched |

Relative pixel workload ~81%, 100%, 121% of documented default; not a claim of actual eye buffer resolution or frame rates. 80/90 Hz optional CLI trials (`--rate 90`). Avoid 120 until hardware characterization. Existing overrides aren't silently cleared. CPU/GPU experimental trial `--experimental-clocks` requests level 3 on both, which may be slower than default; not overclocking or automatic boost. Not available in GUI. Test one variable at a time; stop if nausea/stutter/thermal warning. No changes to CABC; manually compare the headset's advanced display settings if present.

## Shared module

Copy `webxr/adaptive.mjs` into your WebXR project (or import it from an authorized repository). See [integration notes](docs/WEBXR.md). No dependency on ADB. It estimates pacing from XR frame callback timestamps, not GPU utilization or actual compositor FPS. It changes tier after two bad ~2s windows and recovers after eight good windows. No auto refresh changes or mid-session XR framebuffer resize. Scene adapter is intentionally project-owned: use baked lighting, avoid costly runtime shadows and only adjust optional detail.

## QA

Run `python -m unittest discover -s tests -v` and `node --test webxr/adaptive.test.mjs` (Node 20+). See [research](docs/RESEARCH.md) and [hardware protocol](docs/HARDWARE-QA.md). No physical headset validation performed yet. Do not interpret simulator tests as performance claims.
