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

"""How the attacks clean up their captures.

align() lines a capture up with the first capture of the run, on the 2 us after the trigger
where the chip runs the same instructions every time, and high_pass() weakens what is slower than
0.5 MHz and takes away almost all of what is slower than 0.3 MHz. With --low-pass, low_pass()
also weakens what is faster than 10 MHz and takes away almost all of what is faster than 17 MHz,
such as the radio stations a probe picks up. They need no scope or target, so they work on saved
traces too; high_pass() and low_pass() hold about 1.4 MB a trace of 17,500 points while they run,
so give them a long run a few hundred traces at a time.
Aligner keeps the first capture of a run and lines up the others with it, and its clean()
filters one capture, or the SPA's mean of captures: the SPA and the CPA are Aligners.
"""
import numpy as np

from .errors import CaptureError

HIGH_PASS_HZ = 0.5e6
LOW_PASS_HZ = 10e6
TICK = 125e-9               # seconds: one clock tick of an 8 MHz chip
# seconds after the trigger: the trigger pulse, where the chip runs the same instructions every
# time
ALIGN_WINDOW = (0.0, 2e-6)
MAX_LAG = 8                 # samples: how far the alignment looks each way


def high_pass(traces, sample_rate, corner=HIGH_PASS_HZ):
    """The traces through a zero phase high-pass of gain 1 / (1 + (corner / f)^8). Each trace is
    mirrored at both ends first, so that its edges do not ring."""
    t = np.atleast_2d(np.asarray(traces, float))
    n = t.shape[1]
    x = np.concatenate([t[:, ::-1], t, t[:, ::-1]], axis=1)
    f = np.fft.rfftfreq(3 * n, 1 / sample_rate)
    gain = 1 / (1 + (corner / np.maximum(f, 1.0)) ** 8)
    return np.fft.irfft(np.fft.rfft(x, axis=1) * gain, n=3 * n, axis=1)[:, n:2 * n]


def low_pass(traces, sample_rate, corner=LOW_PASS_HZ):
    """The traces through a zero phase low-pass of gain 1 / (1 + (f / corner)^8), each trace
    mirrored at both ends first, as in high_pass()."""
    t = np.atleast_2d(np.asarray(traces, float))
    n = t.shape[1]
    x = np.concatenate([t[:, ::-1], t, t[:, ::-1]], axis=1)
    f = np.fft.rfftfreq(3 * n, 1 / sample_rate)
    gain = 1 / (1 + (f / corner) ** 8)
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


class Aligner:
    """The captures of a run, each lined up with the first one unless raw, and how far each one
    moved."""

    def __init__(self, raw=False, low_pass=False):
        self.raw = raw
        self.low_passed = low_pass and not raw
        self.lags = []              # samples each capture after the first moved
        self.template = None        # the first capture, volts
        self.points = self.sample_interval = self.trigger_index = self.window = None

    def line_up(self, trace):
        """The capture in volts, lined up with the first capture of the run unless raw, and the
        samples it moved (None for the first capture and with raw), for keep()."""
        if self.points is None:
            self.points = len(trace.codes)
            self.sample_interval = trace.sample_interval
            self.trigger_index = trace.trigger_index
            self.window = tuple(round(self.trigger_index + s / self.sample_interval)
                                for s in ALIGN_WINDOW)
        elif len(trace.codes) != self.points:
            raise CaptureError(f'a trace of {len(trace.codes)} points, the first had '
                               f'{self.points}')
        volts, lag = trace.volts(), None
        if not self.raw:
            if self.template is None:
                self.template = volts
            else:
                volts, lag = align(volts, self.template, *self.window)
        return volts, lag

    def clean(self, volts):
        """One trace's volts high-passed, and low-passed too with low_passed; as they are when
        raw."""
        if self.raw:
            return volts
        rate = 1.0 / self.sample_interval
        volts = high_pass(volts, rate)[0]
        return low_pass(volts, rate)[0] if self.low_passed else volts

    def keep(self, lag):
        """Count the lag of a capture the run keeps."""
        if lag is not None:
            self.lags.append(lag)

    def moved(self):
        """One line: how far the captures moved to line up with the first."""
        ns = np.array(self.lags) * self.sample_interval * 1e9
        return (f'alignment: the captures moved up to {np.abs(ns).max():.2f} ns, with a '
                f'standard deviation of {ns.std():.2f} ns')
