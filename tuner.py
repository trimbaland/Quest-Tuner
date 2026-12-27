"""Quest Tuner: opt-in, host-side ADB experiment runner. Python 3.10+; no deps."""
import argparse
import contextlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

PREFIX = 'debug.oculus.'
KEYS = tuple(PREFIX + x for x in ('textureWidth', 'textureHeight', 'refreshRate', 'cpuLevel', 'gpuLevel'))
PROFILES = {
    'comfort': dict(zip(KEYS, ('1512', '1584', '72'))),
    'balanced': dict(zip(KEYS, ('1680', '1760', '72'))),
    'detail': dict(zip(KEYS, ('1848', '1936', '72'))),
}
STATE = Path.home() / '.quest-tuner-session.json'

class TunerError(RuntimeError): pass

class Adb:
    def __init__(self, serial=None): self.serial = serial
    def run(self, *args, select=True):
        command = ['adb'] + (['-s', self.serial] if self.serial and select else []) + list(args)
        try:
            p = subprocess.run(command, capture_output=True, text=True, timeout=15, check=True)
        except (OSError, subprocess.SubprocessError) as e:
            raise TunerError(f'ADB command failed: {command[-2:]}: {e}') from e
        return p.stdout.strip()
    def connect(self):
        rows = [line.split() for line in self.run('devices', select=False).splitlines()[1:] if line.strip()]
        devices = [r[0] for r in rows if len(r) >= 2 and r[1] == 'device']
        if self.serial is None:
            if len(devices) != 1: raise TunerError('Connect exactly one authorized headset or select --serial.')
            self.serial = devices[0]
        if self.serial not in devices: raise TunerError('Selected headset not authorized/connected.')
    def get(self, key): return self.run('shell', 'getprop', key)
    def put(self, key, value):
        if key not in KEYS or not re.fullmatch(r'(?:-?\d{1,8})?', value):
            raise TunerError('Refused unexpected property or value.')
        # adb shell joins argv remotely; explicit shell quotes preserve an empty argument.
        self.run('shell', f"setprop {key} '{value}'")
        if self.get(key) != value: raise TunerError(f'Readback mismatch: {key}')
    def identity(self):
        self.connect()
        model = self.get('ro.product.model')
        if not re.fullmatch(r'(?:Meta |Oculus )?Quest 3S', model, re.I):
            raise TunerError(f'Unsupported/unrecognized model {model!r}; no writes allowed.')
        build = self.get('ro.build.fingerprint')
        if not build: raise TunerError('Missing firmware fingerprint.')
        return {'serial': self.serial, 'model': model, 'build': build}

@contextlib.contextmanager
def lock(state):
    p = state.with_suffix(state.suffix + '.lock')
    try: fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as e: raise TunerError(f'Another run or stale lock: {p}. Remove only after confirming prior process stopped.') from e
    try: yield
    finally: os.close(fd); p.unlink()

def save(state, journal):
    tmp = state.with_suffix(state.suffix + '.tmp')
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as f:
        json.dump(journal, f, indent=2); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, state)

def plan(profile, clocks=False, rate=None):
    values = PROFILES[profile].copy()
    if rate is not None:
        if rate not in (72, 80, 90): raise TunerError('Prototype allows 72/80/90 Hz only.')
        values[KEYS[2]] = str(rate)
    if clocks: values.update({KEYS[3]: '3', KEYS[4]: '3'})
    return values

def restore(adb, state=STATE):
    with lock(state): return _restore(adb, state)

def _restore(adb, state):
    if not state.exists(): raise TunerError('No saved session to restore.')
    j = json.loads(state.read_text())
    if j['identity'] != adb.identity(): raise TunerError('Headset or firmware changed; refusing stale restore. Reboot and inspect manually.')
    errors = []
    for key in reversed(j['attempted']):
        try: adb.put(key, j['before'][key])
        except Exception as e: errors.append(f'{key}: {e}')
    if errors: raise TunerError('Restore incomplete; journal retained. Retry or reboot and inspect: ' + '; '.join(errors))
    state.unlink()
    return 'Saved property values restored and read back. Restart the affected app/session; verify behavior.'

def apply(adb, profile, *, commit=False, clocks=False, rate=None, state=STATE):
    target = plan(profile, clocks, rate)
    with lock(state):
        identity = adb.identity()
        before = {key: adb.get(key) for key in target}
        if any(not re.fullmatch(r'(?:-?\d{1,8})?', v) for v in before.values()):
            raise TunerError('Unexpected original value; cannot guarantee restore.')
        result = {'identity': identity, 'before': before, 'requested': target, 'write': commit,
                  'note': 'Property readback is not proof of effective rendering settings.'}
        if not commit: return result
        if state.exists(): raise TunerError('Previous session journal exists: restore it before applying another profile.')
        journal = {**result, 'attempted': []}
        save(state, journal)
        try:
            for key, value in target.items():
                journal['attempted'].append(key); save(state, journal)
                adb.put(key, value)
        except BaseException:
            try: _restore(adb, state)
            except Exception as e: print(f'Automatic rollback failed: {e}', file=sys.stderr)
            raise
        return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--serial'); sub = p.add_subparsers(dest='command', required=True)
    sub.add_parser('inspect'); sub.add_parser('restore')
    a = sub.add_parser('apply'); a.add_argument('profile', choices=PROFILES); a.add_argument('--commit', action='store_true', help='Actually write experimental global overrides'); a.add_argument('--experimental-clocks', action='store_true'); a.add_argument('--rate', type=int, choices=[72,80,90])
    args = p.parse_args(); adb = Adb(args.serial)
    try:
        if args.command == 'inspect':
            out = {'identity': adb.identity(), 'properties': {key: adb.get(key) for key in KEYS}, 'pending_restore': STATE.exists()}
        elif args.command == 'restore': out = restore(adb)
        else: out = apply(adb, args.profile, commit=args.commit, clocks=args.experimental_clocks, rate=args.rate)
        print(json.dumps(out, indent=2)); return 0
    except (TunerError, OSError, ValueError, KeyError) as e: print(f'Error: {e}', file=sys.stderr); return 1

if __name__ == '__main__': sys.exit(main())
