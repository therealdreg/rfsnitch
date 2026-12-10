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

"""SPA, simple power analysis, of a password check.

The target compares the attempt with its password one character at a time and stops at the
first wrong one, so each right character keeps the chip working a little longer and its trace
parts from the others later. For each position the attack sends a reference attempt with '~'
there, a character that is never in the password, then the 36 candidates a-z and 0-9, each M
times. Each capture is lined up with the first capture of the run, on the trigger pulse, and
the M captures of each attempt are averaged and high-passed. A candidate's score adds up how far
its mean trace is from the reference's over 8 us: from the trigger on at the first position, and
at the next ones from where the previous position's character left its reference. The best
score is taken when it stands out by more than 5 standard deviations of the other 35; when none
does, M doubles. It ends when the target answers OK.

The functions before Spa need no scope or target, so they work on saved traces too.
"""
import argparse
import contextlib
import os
import signal
import sys
import time
from dataclasses import dataclass, replace

import numpy as np

from .autooffset import capture_traces, probe, say
from .errors import CaptureError, RfsnitchError, Stopped
from .scopes import Settings, open_scope
from .targets import PasswordTarget
from .targets.password import MAX_LENGTH

ALPHABET = 'abcdefghijklmnopqrstuvwxyz0123456789'
REFERENCE = '~'
THRESHOLD = 5.0
MAX_AVERAGES = 256
HIGH_PASS_HZ = 0.5e6
TICK = 125e-9               # seconds: one clock tick of an 8 MHz chip
# seconds after the trigger: the trigger pulse, where every attempt runs the same instructions
ALIGN_WINDOW = (0.0, 2e-6)
MAX_LAG = 8                 # samples: how far the alignment looks each way
SCORE_WINDOW = 8e-6         # seconds: the difference lasts about 6 us after the departure
# 28 us of trace at 500 MSa/s, the trigger 2 divisions from the left edge
SETTINGS = Settings(channel=1, coupling='DC', impedance=1e6, bandwidth_limit=20e6, probe=1.0,
                    volts_per_div=0.2, offset=0.0, time_per_div=2e-6, points=14000,
                    trigger_source='EXT', trigger_slope='rise', trigger_level=0.15,
                    trigger_delay=10e-6)
TRIGGER_HINT = ('is the wire from the target\'s trigger pin, PC0 (A0 on an Arduino), on the '
                'scope\'s EXT input, and the trigger level right?')


def high_pass(traces, sample_rate, corner=HIGH_PASS_HZ):
    """The traces through a zero phase high-pass of gain 1 / (1 + (corner / f)^8). Each trace is
    mirrored at both ends first, so that its edges do not ring."""
    t = np.atleast_2d(np.asarray(traces, float))
    n = t.shape[1]
    x = np.concatenate([t[:, ::-1], t, t[:, ::-1]], axis=1)
    f = np.fft.rfftfreq(3 * n, 1 / sample_rate)
    gain = 1 / (1 + (corner / np.maximum(f, 1.0)) ** 8)
    return np.fft.irfft(np.fft.rfft(x, axis=1) * gain, n=3 * n, axis=1)[:, n:2 * n]


def tick_width(sample_interval):
    """The samples in one tick of an 8 MHz chip, at least 1."""
    return max(1, round(TICK / sample_interval))


def align(volts, template, first, last):
    """volts lined up with template, and the lag in samples. The lag is the shift, whole samples
    up to MAX_LAG each way, at which volts[first:last] matches template[first:last] best, both
    with their mean taken out, refined by a parabola through the best match and its two
    neighbors. volts is then moved back by the lag, between samples by linear interpolation,
    its first and last values held at the ends. CaptureError when the template is flat there or
    the best match is at the end of the search."""
    if first < MAX_LAG or last + MAX_LAG > len(volts) or last <= first:
        raise ValueError(f'samples {first} to {last}, and {MAX_LAG} more each side, are not all '
                         f'in a trace of {len(volts)}')
    if np.ptp(template[first:last]) == 0:
        raise CaptureError(f'the template is flat in samples {first} to {last}: nothing to line '
                           'a capture up with')
    t = template[first:last] - template[first:last].mean()
    match = []
    for shift in range(-MAX_LAG, MAX_LAG + 1):
        w = volts[first + shift:last + shift]
        match.append(float(np.dot(w - w.mean(), t)))
    k = int(np.argmax(match))
    if k in (0, 2 * MAX_LAG):
        raise CaptureError(f'a capture matches the template best {k - MAX_LAG:+d} samples away, '
                           'at the end of the search: is the trigger right?')
    a, b, c = match[k - 1], match[k], match[k + 1]
    lag = k - MAX_LAG + (0.5 * (a - c) / (a - 2 * b + c) if a - 2 * b + c < 0 else 0.0)
    n = np.arange(len(volts))
    return np.interp(n + lag, n, volts), lag


def departs(v, ref, others, width):
    """The first sample from which the moving average of |v - ref| over `width` samples stays,
    for `width` samples, above the other traces' mean plus 5 of their standard deviations: where
    the right candidate leaves the reference. None when it never does."""
    box = np.ones(width) / width
    e = np.convolve(np.abs(v - ref), box, 'same')
    m = np.array([np.convolve(np.abs(x - ref), box, 'same') for x in others])
    above = e > m.mean(0) + 5 * m.std(0)
    run = np.convolve(above, np.ones(width), 'valid') == width
    return int(np.argmax(run)) if run.any() else None


def scores(means, ref, start, stop):
    """For each mean trace, the sum of |mean - ref| over samples start to stop - 1."""
    return np.abs(np.asarray(means, float) - ref)[:, start:stop].sum(axis=1)


def stand_out(scores):
    """The index of the highest score, and by how many standard deviations of the others (ddof 1)
    it stands above their mean: inf when the others are all equal and it is above them, 0 when
    it is not above them."""
    s = np.asarray(scores, float)
    best = int(np.argmax(s))
    others = np.delete(s, best)
    spread, excess = float(others.std(ddof=1)), float(s[best] - others.mean())
    z = excess / spread if spread > 0 else (float('inf') if excess > 0 else 0.0)
    return best, z


@dataclass
class Position:
    chosen: str
    z: float
    averages: int
    start: int                  # the sample from which the scores are summed
    departs: int                # where the chosen trace leaves the reference; None: not found
    reference: np.ndarray       # its mean trace, volts
    candidates: np.ndarray      # the 36 mean traces in ALPHABET's order, volts


class Spa:
    def __init__(self, scope, target, averages=1, raw=False, timeout=2.0, note=say,
                 stopping=None):
        self.scope, self.target = scope, target
        self.averages, self.raw, self.timeout, self.note = averages, raw, timeout, note
        self.stopping = stopping    # asked between captures: True stops the run
        self.captures = 0
        self.lags = []              # samples each capture moved to line up with the first
        self.template = None        # the first capture, volts
        self.points = self.sample_interval = self.trigger_index = self.window = None

    def mean_trace(self, text, m, settled=True):
        """The mean of m captures of the attempt `text`, and the target's answer. Unless raw,
        each capture is lined up with the first capture of the run, and the mean is high-passed.
        Unless `settled`, one capture is thrown away first. A capture after which the target sent
        more than its answer, or that does not line up, is done again."""
        answers, total, clipped = [], 0.0, 0
        lo, hi = self.scope.code_range()

        def fire():
            answers.append(self.target.attempt(text))

        def check(trace):
            nonlocal total, clipped
            self.target.check_quiet()
            total = total + self.volts(trace)
            clipped += int(((trace.codes <= lo) | (trace.codes >= hi)).sum())

        capture_traces(self.scope, fire, m, self.timeout, resync=self.target.resync,
                       note=self.note, settled=settled, stopping=self.stopping, check=check)
        if clipped:
            self.note(f'warning: {clipped} samples clipped with {text!r}: a larger volts per '
                      'division leaves room')
        mean = total / m
        if not self.raw:
            mean = high_pass(mean, 1.0 / self.sample_interval)[0]
        return mean, answers[-1]

    def volts(self, trace):
        """The capture in volts, lined up with the first capture of the run unless raw."""
        if self.points is None:
            self.points = len(trace.codes)
            self.sample_interval = trace.sample_interval
            self.trigger_index = trace.trigger_index
            self.window = tuple(round(self.trigger_index + s / self.sample_interval)
                                for s in ALIGN_WINDOW)
        elif len(trace.codes) != self.points:
            raise CaptureError(f'a trace of {len(trace.codes)} points, the first had '
                               f'{self.points}')
        volts = trace.volts()
        if not self.raw:
            if self.template is None:
                self.template = volts
            else:
                volts, lag = align(volts, self.template, *self.window)
                self.lags.append(lag)
        self.captures += 1
        return volts

    def run(self, on_position=None):
        """Find the password. Returns it and its Positions; on_position(positions), when given,
        is called after each position."""
        found, m, positions = '', self.averages, []
        settled = False                     # the first capture after the settings goes
        began = time.perf_counter()
        while len(found) < MAX_LENGTH:
            t0 = time.perf_counter()
            ref, _ = self.mean_trace(found + REFERENCE, m, settled)
            settled = True
            if not positions:
                start = max(0, round(self.trigger_index))
            elif positions[-1].departs is None:
                start = positions[-1].start
            else:
                start = positions[-1].departs
            stop = min(self.points, start + round(SCORE_WINDOW / self.sample_interval))
            means, answers = [], []
            for c in ALPHABET:
                v, answer = self.mean_trace(found + c, m)
                means.append(v)
                answers.append(answer)
            best, z = stand_out(scores(means, ref, start, stop))
            self.note(f'position {len(found)}: {ALPHABET[best]!r} at {z:.1f} sigma, M = {m}, '
                      f'{time.perf_counter() - t0:.0f} s')
            if not z > THRESHOLD:
                if 2 * m > MAX_AVERAGES:
                    raise CaptureError(f'no character stands out at position {len(found)}, even '
                                       f'with M = {m}')
                m *= 2
                n = (len(ALPHABET) + 1) * m
                eta = n * (time.perf_counter() - began) / self.captures
                eta = f'{eta:.0f} s' if eta < 120 else f'{eta / 60:.0f} min'
                self.note(f'no character stands out at position {len(found)}: again with M = {m}, '
                          f'{n} captures, about {eta}')
                continue
            others = [x[start:] for i, x in enumerate(means) if i != best]
            where = departs(means[best][start:], ref[start:], others,
                            tick_width(self.sample_interval))
            positions.append(Position(ALPHABET[best], z, m, start,
                                      None if where is None else where + start, ref,
                                      np.array(means)))
            found += ALPHABET[best]
            if on_position:
                on_position(positions)
            if answers[best] == 'OK':
                return found, positions
        raise CaptureError(f'the target did not answer OK after {MAX_LENGTH} characters: this '
                           f'tool reads passwords of up to {MAX_LENGTH} characters')

    def moved(self):
        """One line: how far the captures moved to line up with the first."""
        ns = np.array(self.lags) * self.sample_interval * 1e9
        return (f'alignment: the captures moved up to {np.abs(ns).max():.2f} ns, with a '
                f'standard deviation of {ns.std():.2f} ns')


def save(path, spa, positions, settings):
    """Each position's mean traces and results, for plotting. The file holds password,
    alphabet, sample_rate (samples per second), trigger_index, volts_per_div, offset (volts),
    aligned and high_passed (False with --raw), lags (the samples each capture moved to line up
    with the first) and, one entry per position, chosen, z, averages, start, departs (-1 where
    not found), reference (the reference attempt's mean trace, volts) and candidates (the 36
    mean traces in alphabet's order, volts)."""
    np.savez(path, password=''.join(p.chosen for p in positions), alphabet=ALPHABET,
             sample_rate=float(round(1.0 / spa.sample_interval)),
             trigger_index=spa.trigger_index, volts_per_div=settings.volts_per_div,
             offset=settings.offset, aligned=not spa.raw, high_passed=not spa.raw,
             lags=np.array(spa.lags, float),
             chosen=np.array([p.chosen for p in positions]),
             z=np.array([p.z for p in positions]),
             averages=np.array([p.averages for p in positions]),
             start=np.array([p.start for p in positions]),
             departs=np.array([-1 if p.departs is None else p.departs for p in positions]),
             reference=np.array([p.reference for p in positions], np.float32),
             candidates=np.array([p.candidates for p in positions], np.float32))


def scope_spec(text):
    """auto, a VISA resource, or the scope's LAN address."""
    return text if text.lower() == 'auto' or '::' in text else f'TCPIP0::{text}::INSTR'


def main(argv=None):
    p = argparse.ArgumentParser(description='Find the password of the target firmware by SPA.')
    p.add_argument('--port', required=True,
                   help='the serial port of the target: COM5, /dev/ttyUSB0, /dev/cu.usbserial-XXXX')
    p.add_argument('--scope', default='auto',
                   help="auto (the default) tries the LAN address in RFSNITCH_SCOPE_LAN, then "
                        "USB; or give the scope's LAN address or a VISA resource")
    p.add_argument('--averages', type=int, default=1, metavar='M',
                   help='captures averaged per attempt to start with, 1 to 256 (default 1); M '
                        'doubles when no character stands out')
    p.add_argument('--raw', action='store_true',
                   help='average the captures as they come, with no alignment and no 0.5 MHz '
                        'high-pass')
    p.add_argument('--offset', type=float, metavar='VOLTS',
                   help="the scope's offset; by default it is centered on the target's traces")
    p.add_argument('--channel', type=int, default=SETTINGS.channel, metavar='N',
                   help='the scope channel of the amplifier (default %(default)s)')
    p.add_argument('--volts-per-div', type=float, default=SETTINGS.volts_per_div, metavar='VOLTS',
                   help='the vertical scale of that channel (default %(default)s)')
    p.add_argument('--trigger-level', type=float, default=SETTINGS.trigger_level, metavar='VOLTS',
                   help='the trigger level on the EXT input (default %(default)s)')
    p.add_argument('--save', metavar='FILE',
                   help='write the mean traces of each position to this .npz file, a new one')
    a = p.parse_args(argv)
    if not 1 <= a.averages <= MAX_AVERAGES:
        p.error(f'--averages: 1 to {MAX_AVERAGES}')
    if not a.volts_per_div > 0:
        p.error('--volts-per-div: more than 0')
    if a.save:
        if not a.save.endswith('.npz'):
            a.save += '.npz'
        try:
            open(a.save, 'xb').close()      # a bad name or a file there already fails now
        except (OSError, ValueError) as e:
            p.error(f'--save: {e}')
    stop, saved = [], []

    def on_ctrl_c(signum, frame):
        if stop:
            raise KeyboardInterrupt
        stop.append(signum)
        print('Ctrl+C: stopping after this capture; Ctrl+C again quits as soon as the scope or '
              'the chip answers', file=sys.stderr, flush=True)

    old_handler = signal.signal(signal.SIGINT, on_ctrl_c)
    scope = target = spa = None
    try:
        scope = open_scope(scope_spec(a.scope), timeout=10.0)
        target = PasswordTarget(a.port)
        target.reset()
        target.attempt(REFERENCE)
        settings = replace(SETTINGS, channel=a.channel, volts_per_div=a.volts_per_div,
                           trigger_level=a.trigger_level)
        if a.offset is None:
            settings, _ = probe(scope, settings, lambda: target.attempt(REFERENCE),
                                resync=target.resync, stopping=lambda: bool(stop),
                                check=lambda trace: target.check_quiet())
        else:
            settings = replace(settings, offset=a.offset)
        scope.configure(settings)
        spa = Spa(scope, target, a.averages, a.raw, stopping=lambda: bool(stop))

        def on_position(positions):
            if a.save:
                save(a.save, spa, positions, settings)
                saved.append(len(positions))

        t0 = time.perf_counter()
        password, _ = spa.run(on_position)
        print(f'password: {password}')
        print(f'{spa.captures} captures in {time.perf_counter() - t0:.0f} s')
        return 0
    except (Stopped, KeyboardInterrupt):
        print('stopped')
        return 130
    except ImportError as e:
        print(f'spa: {e}: pip install -r requirements.txt', file=sys.stderr)
        return 1
    except (RfsnitchError, ValueError, OSError) as e:
        message = str(e)
        if isinstance(e, CaptureError) and message.startswith('no trigger'):
            message += f': {TRIGGER_HINT}'
        print(f'spa: {message}', file=sys.stderr)
        return 1
    finally:
        if spa is not None and spa.lags:
            print(spa.moved())
        if target is not None:
            target.close()
        if scope is not None:
            scope.close()
        if a.save and not saved:
            with contextlib.suppress(OSError):
                os.remove(a.save)           # the empty file made above
        signal.signal(signal.SIGINT, old_handler)
