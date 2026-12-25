# MIT License - rfsnitch
# ---------------------------------------------------------------------------
# Copyright (c) [2026] by David Reguera Garcia aka Dreg
# Copyright (c) [2026] by SKAYARA aka Clara Contreras Nevares
# https://github.com/therealdreg/rfsnitch
# https://www.rootkit.es
# X @therealdreg
# dreg@rootkit.es
# ---------------------------------------------------------------------------
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

"""CPA, correlation power analysis, of AES-128.

The first round of AES looks up the S-box with each byte of the plaintext XOR the same byte of
the key. The current the chip draws each time it handles the result depends a little on its
value, and the attack models that with the Hamming weight of the result, its number of 1 bits.
It sends random plaintexts and captures the trace of each encryption. Then, for each of the 16
key bytes and each of the 256 guesses of it, it predicts that Hamming weight in every trace and
takes the Pearson correlation of the prediction with the traces, sample by sample. The right
guess predicts what the chip handled, so its correlation is the farthest from zero, at a time
the chip handles that byte. The sign changes from one moment to the next, and a transformer
connected the other way round turns the trace over, so the largest |correlation| wins. Each
capture is lined up with the first capture of the run and high-passed, and low-passed too
with --low-pass, with the same functions as spa.py. Every 50 traces the attack runs on all
the traces so far, and the run stops as soon as the key found encrypts the first plaintext to
the ciphertext the chip answered.

The functions before Cpa need no scope or target, so they work on saved traces too.
"""
if __name__ == '__main__':          # run as a file of this folder, where its imports cannot work
    raise SystemExit('cpa: run the cpa.py in the folder above this one, the folder with '
                     'requirements.txt')
import argparse
import contextlib
import os
import signal
import sys
import time
import zipfile
import zlib
from dataclasses import asdict, dataclass, replace

import numpy as np

from .aes import HW, SBOX, encrypt
from .autooffset import capture_traces, probe, say
from .cli import (SCOPE_OPTIONS, CtrlC, add_low_pass_option, add_scope_options, check_save,
                  defaults, failed, scope_spec, write_npz)
from .errors import RfsnitchError, Stopped
from .scopes import Settings, open_scope
from .targets import AesTarget
from .traces import Aligner

TRACES = 1000
EVERY = 50
PROGRESS = 60               # seconds between the lines of a long capture that say how far it got
# 70 us of trace, from 5 us before the trigger to 65 us after it: the trigger pulse, on which the
# captures are lined up, the first round's 16 S-box loads, which end about 44 us after the
# trigger at 8 MHz, and the stores and MixColumns after them, where most bytes leak more. The X-E
# records it as 17,500 points at 250 MSa/s.
SETTINGS = Settings(channel=1, coupling='DC', impedance=1e6, bandwidth_limit=20e6, probe=1.0,
                    volts_per_div=0.2, offset=0.0, time_per_div=5e-6, points=14000,
                    trigger_source='EXT', trigger_slope='rise', trigger_level=0.15,
                    trigger_delay=30e-6)
# MODEL[x] is the Hamming weight of Sbox(x)
MODEL = np.frombuffer(HW, np.uint8)[np.frombuffer(SBOX, np.uint8)].astype(np.float32)


def standardize(x):
    """Each column of x minus its mean, over its norm, so that the Pearson correlation of two
    columns is their dot product. A column that does not change comes out as zeros."""
    x = np.asarray(x, np.float32)
    x = x - x.mean(axis=0, dtype=np.float64).astype(np.float32)
    norm = np.sqrt(np.einsum('ij,ij->j', x, x))
    x *= np.divide(1.0, norm, out=np.zeros_like(norm), where=norm > 0)
    return x


def predictions(plaintexts, byte):
    """For each trace (a row) and each guess of key byte `byte` (a column), the Hamming weight of
    Sbox(plaintext byte XOR guess), standardized."""
    p = np.asarray(plaintexts, np.uint8)[:, byte, None]
    return standardize(MODEL[p ^ np.arange(256, dtype=np.uint8)])


@dataclass
class KeyByte:
    guess: int
    peak: float                 # its largest |correlation|
    wrong: float                # the largest |correlation| of the 255 other guesses
    sample: int                 # where its peak is


def attack(traces, plaintexts):
    """The 16 key bytes as KeyBytes: for each, the guess whose correlation with the traces is
    the largest in magnitude, anywhere in them."""
    t = standardize(traces)
    found = []
    for byte in range(16):
        r = np.abs(predictions(plaintexts, byte).T @ t)         # 256 guesses x samples
        peaks = r.max(axis=1)
        guess = int(np.argmax(peaks))
        found.append(KeyByte(guess, float(peaks[guess]), float(np.delete(peaks, guess).max()),
                             int(np.argmax(r[guess]))))
    return found


def find_key(get, total, every=EVERY, note=say):
    """The attack on the first `every` traces, then on the first 2 * every, and so on up to
    `total`, until the key found encrypts the first plaintext to the first ciphertext. get(n)
    returns the first n traces, plaintexts and ciphertexts. Returns the key (None when none
    checked out), the number of traces of the last attack and its KeyBytes."""
    n, t0 = 0, time.perf_counter()
    while n < total:
        n = min(n + every, total)
        traces, plaintexts, ciphertexts = get(n)
        found = attack(traces, plaintexts)
        key = bytes(b.guess for b in found)
        right = encrypt(key, bytes(plaintexts[0])) == bytes(ciphertexts[0])
        note(f'{n} traces: {key.hex()} {"checks out" if right else "does not check out"}, '
             f'{time.perf_counter() - t0:.0f} s')
        if right:
            return key, n, found
    return None, n, found


def load(path):
    """The traces, plaintexts, ciphertexts and times of a file that save() wrote."""
    try:
        with open(path, 'rb') as f, np.load(f) as z:
            traces, plaintexts, ciphertexts, times = (
                z[k] for k in ('traces', 'plaintexts', 'ciphertexts', 'times'))
    except (EOFError, KeyError, RuntimeError, TypeError, ValueError, zipfile.BadZipFile,
            zlib.error) as e:
        raise ValueError(f'{path}: not a file of cpa.py --save ({e})') from e
    if not (traces.ndim == 2 and traces.size and times.shape == traces.shape[1:]
            and plaintexts.shape == ciphertexts.shape == (len(traces), 16)):
        raise ValueError(f'{path}: its traces, plaintexts, ciphertexts and times do not match')
    if not (traces.dtype.kind in 'fiu' and times.dtype.kind in 'fiu' and all(
            x.dtype.kind in 'iu' and x.min() >= 0 and x.max() <= 255
            for x in (plaintexts, ciphertexts))):
        raise ValueError(f'{path}: its plaintexts and ciphertexts must be bytes, 0 to 255, and '
                         'its traces and times numbers')
    if not (np.isfinite(traces).all() and np.isfinite(times).all()):
        raise ValueError(f'{path}: its traces and times must be finite numbers')
    return traces, plaintexts.astype(np.uint8), ciphertexts.astype(np.uint8), times


class Cpa(Aligner):
    """Traces of the target encrypting random plaintexts."""

    def __init__(self, scope, target, raw=False, timeout=2.0, note=say, stopping=None,
                 low_pass=False):
        super().__init__(raw, low_pass)
        self.scope, self.target, self.timeout, self.note = scope, target, timeout, note
        self.stopping = stopping    # asked between captures: True stops the run
        self.traces, self.plaintexts, self.ciphertexts = [], [], []
        self.settled = False        # the first capture after the settings goes

    def capture(self, n):
        """Capture until there are n traces, each of a new random plaintext. A capture after
        which the target sent more than its answer, or that does not line up, is done again.
        Every PROGRESS seconds it says how many traces it has and about how long the rest take."""
        sent, clipped, first = [], 0, len(self.traces)
        lo, hi = self.scope.code_range()
        began = shown = time.perf_counter()

        def fire():
            plaintext = os.urandom(16)
            sent[:] = [plaintext, self.target.encrypt(plaintext)]

        def check(trace):
            nonlocal clipped, shown
            self.target.check_quiet()
            volts, lag = self.volts(trace)
            self.traces.append(volts.astype(np.float32))
            self.plaintexts.append(sent[0])
            self.ciphertexts.append(sent[1])
            self.keep(lag)
            clipped += int(((trace.codes <= lo) | (trace.codes >= hi)).sum())
            now = time.perf_counter()
            if now - shown >= PROGRESS and len(self.traces) < n:
                shown = now
                left = (n - len(self.traces)) * (now - began) / (len(self.traces) - first)
                left = f'{left:.0f} s' if left < 120 else f'{left / 60:.0f} min'
                self.note(f'captured {len(self.traces)} of {n} traces, the rest in about {left}')

        capture_traces(self.scope, fire, n - len(self.traces), self.timeout,
                       resync=self.target.resync, note=self.note, settled=self.settled,
                       stopping=self.stopping, check=check)
        self.settled = True
        if clipped:
            self.note(f'warning: {clipped} {"sample" if clipped == 1 else "samples"} clipped in '
                      f'traces {first + 1} to {n}: a larger volts per division leaves room')

    def volts(self, trace):
        """The capture in volts, lined up with the first capture of the run and through clean()
        unless raw, and the samples it moved, as line_up() gives them."""
        volts, lag = self.line_up(trace)
        return self.clean(volts), lag

    def arrays(self):
        """The traces (volts, a row each), plaintexts and ciphertexts (16 bytes a row) so far."""
        return (np.array(self.traces, np.float32),
                np.frombuffer(b''.join(self.plaintexts), np.uint8).reshape(-1, 16),
                np.frombuffer(b''.join(self.ciphertexts), np.uint8).reshape(-1, 16))

    def times(self):
        """The seconds from the trigger to each sample."""
        return (np.arange(self.points) - self.trigger_index) * self.sample_interval


def save(path, cpa, settings):
    """The traces so far, for --load or for plotting. The file holds traces (volts, float32, a
    row each), plaintexts and ciphertexts (16 bytes a row), times (the seconds from the trigger
    to each sample), sample_rate (samples per second), trigger_index, aligned and high_passed
    (False with --raw), low_passed (True with --low-pass), lags (the samples each capture after
    the first moved to line up with it) and the scope's settings, one entry each: channel,
    volts_per_div, offset and the others of Settings."""
    traces, plaintexts, ciphertexts = cpa.arrays()
    write_npz(path, traces=traces, plaintexts=plaintexts, ciphertexts=ciphertexts,
              times=cpa.times(), sample_rate=float(round(1.0 / cpa.sample_interval)),
              trigger_index=cpa.trigger_index, aligned=not cpa.raw, high_passed=not cpa.raw,
              low_passed=cpa.low_passed, lags=np.array(cpa.lags, float), **asdict(settings))


def main(argv=None):
    p = argparse.ArgumentParser(description='Find the AES-128 key of the target firmware by CPA.')
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument('--port',
                        help='the serial port of the target: COM5, /dev/ttyUSB0, '
                             '/dev/cu.usbserial-XXXX')
    source.add_argument('--load', metavar='FILE',
                        help='attack the traces of a file that --save wrote, with no scope or '
                             'target')
    p.add_argument('--traces', type=int, default=TRACES, metavar='N',
                   help='use at most N traces (default %(default)s)')
    p.add_argument('--every', type=int, default=EVERY, metavar='N',
                   help='run the attack every N traces (default %(default)s), and stop as soon '
                        'as the key found encrypts the first plaintext to the ciphertext the '
                        'chip sent; each attack takes all the traces so far, so a small N is '
                        'slow')
    p.add_argument('--raw', action='store_true',
                   help='keep the captures as they come, with no alignment and no 0.5 MHz '
                        'high-pass')
    add_low_pass_option(p, ('--raw', '--load'))
    add_scope_options(p, SETTINGS)
    p.add_argument('--save', metavar='FILE',
                   help='write the traces, their plaintexts and their ciphertexts to this .npz '
                        'file, a new one')
    a = p.parse_args(argv)
    if a.traces < 1:
        p.error('--traces: 1 or more')
    if a.every < 1:
        p.error('--every: 1 or more')
    first = None
    if a.load is not None:
        given = [f'--{name.replace("_", "-")}' for name in SCOPE_OPTIONS
                 if getattr(a, name) is not None]
        given += [option for option, on in (('--raw', a.raw), ('--low-pass', a.low_pass),
                                             ('--save', a.save is not None)) if on]
        if given:
            p.error(f'{", ".join(given)}: not with --load')
    else:
        if a.raw and a.low_pass:
            p.error('--raw and --low-pass: one or the other')
        first = defaults(p, a, SETTINGS)
        if a.save is not None:
            check_save(p, a)
    ctrl_c, saved, failure = CtrlC(), [], None
    # --load reads no device, so Ctrl+C can stop it at once
    old_handler = signal.signal(signal.SIGINT,
                                signal.default_int_handler if a.load is not None else ctrl_c)
    scope = target = cpa = settings = None
    try:
        if a.load is not None:
            try:
                traces, plaintexts, ciphertexts, times = load(a.load)
            except MemoryError as e:    # load() reads every trace: --traces cannot help
                raise ValueError(f'{a.load}: not enough memory to load it ({e})') from e
            total = min(a.traces, len(traces))

            def get(n):
                return traces[:n], plaintexts[:n], ciphertexts[:n]
        else:
            scope = open_scope(scope_spec(a.scope), timeout=10.0)
            target = AesTarget(a.port)
            target.reset()
            target.encrypt(bytes(16))
            if a.offset is None:
                settings, _ = probe(scope, first, lambda: target.encrypt(bytes(16)),
                                    resync=target.resync, stopping=ctrl_c.stopping,
                                    check=lambda trace: target.check_quiet())
            else:
                settings = replace(first, offset=a.offset)
            scope.configure(settings)
            cpa = Cpa(scope, target, a.raw, stopping=ctrl_c.stopping, low_pass=a.low_pass)
            total = a.traces

            def get(n):
                cpa.capture(n)
                if a.save:
                    save(a.save, cpa, settings)
                    saved.append(n)
                return cpa.arrays()
        t0 = time.perf_counter()
        key, n, found = find_key(get, total, a.every)
        if cpa is not None:
            times = cpa.times()
        print('byte  guess  peak |r|  best wrong  at (us)')
        for i, b in enumerate(found):
            print(f'{i:4d}     {b.guess:02x}  {b.peak:8.3f}  {b.wrong:10.3f}  '
                  f'{times[b.sample] * 1e6:7.2f}')
        if key is None:
            hint = f'try more traces, such as --traces {2 * n}'
            if a.load is not None and n == len(traces):
                hint = f'the file holds only {n} traces'
            elif a.load is None:
                hint = f'check the setup as "Run the CPA yourself" in the README says, or {hint}'
            failure = f'the key found with {n} traces does not check out: {hint}'
            return 1
        print(f'key: {key.hex()}')
        if key.isascii() and key.decode('ascii').isprintable():
            print(f'key as text: {key.decode("ascii")}')
        print(f'found with {n} traces in {time.perf_counter() - t0:.0f} s')
        return 0
    except (Stopped, KeyboardInterrupt):
        print('stopped')
        return 130
    except MemoryError:
        failure = 'not enough memory for so many traces: try fewer, with --traces'
        return 1
    except (ImportError, RfsnitchError, ValueError, OSError) as e:
        failure = e                         # its message goes last, after the lines below
        return 1
    finally:
        try:
            if cpa is not None and cpa.lags:
                print(cpa.moved(), flush=True)
            if a.save and cpa is not None and len(cpa.traces) > (saved[-1] if saved else 0):
                try:                        # the traces since the last save, when a run stops
                    save(a.save, cpa, settings)
                    saved.append(len(cpa.traces))
                    print(f'saved {len(cpa.traces)} traces in {a.save}')
                except (OSError, ValueError, KeyboardInterrupt, MemoryError) as e:
                    kept = (f'it keeps the {saved[-1]} traces saved before' if saved
                            else 'nothing was saved')
                    print(f'cpa: --save: {str(e) or type(e).__name__}: {kept}', file=sys.stderr)
        finally:
            if target is not None:
                target.close()
            if scope is not None:
                scope.close()
            if a.save and not saved:
                with contextlib.suppress(OSError):
                    os.remove(a.save)       # the empty file made at the start
            signal.signal(signal.SIGINT, old_handler)
            if failure is not None:
                sys.stdout.flush()          # the lines above come first, also through a pipe
                if isinstance(failure, BaseException):
                    failed('cpa', failure)
                else:
                    print(f'cpa: {failure}', file=sys.stderr)
