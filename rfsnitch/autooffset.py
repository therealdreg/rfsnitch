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

"""The offset that centers the target's own traces in the scope's window.

The trace through the transformer has larger peaks on one side, and which side depends on how
the transformer is connected: turned around, the trace comes out inverted. A fixed offset that
suits one way can clip the other. probe() sets the offset to 0, takes a few traces of the target,
and choose_offset() centers the window on them, so either way fits with nothing set by hand.
The attacks do not care about the sign: they compare traces of the same run.
"""
from dataclasses import asdict, dataclass, replace

import numpy as np

from .errors import BlockError, CaptureError, LinkError, SetupError, Stopped

PROBE_TRACES = 10
PERCENTILES = (0.05, 99.95)
GRID_DIV = 0.2          # the offset's step, in divisions
INSIDE_CODES = 2        # the lowest and highest samples kept this many codes from the ends
MOVE_DIV = 1.0          # after a clipped side, the other side's peak this far inside
FULL = 0.8              # warn above this share of the window
FEW_CODES = 10          # warn when the traces span fewer codes than this


def say(*text):
    """print() that shows at once, also through a pipe."""
    print(*text, flush=True)


@dataclass
class Choice:
    offset: float           # the offset to set next
    done: bool              # True: centered; False: one side clipped, probe again at `offset`
    v_min: float
    v_max: float
    p_low: float            # the 0.05 and 99.95 percentiles, volts
    p_high: float
    median: float
    clipped_low: int        # samples at the lowest code
    clipped_high: int       # samples at the highest code
    polarity: str           # 'positive' or 'negative': the side of the larger peaks
    ratio: float            # the larger peak over the smaller, measured from the median
    span: float             # (p_high - p_low) over the window
    window: tuple           # the window in volts at `offset`
    warning: str = ''

    def as_dict(self):
        return asdict(self)

    def describe(self, at):
        clip = ''.join(f', {n} {"sample" if n == 1 else "samples"} at the {end} code'
                       for n, end in ((self.clipped_low, 'lowest'), (self.clipped_high, 'highest'))
                       if n)
        return (f'auto offset, probe at {at:+g} V: {self.v_min:+.3f} to {self.v_max:+.3f} V '
                f'({self.p_low:+.3f} to {self.p_high:+.3f} V at 0.05 and 99.95 %), the larger '
                f'peaks {self.polarity}, {self.ratio:.1f} times the others{clip}')


def snap(x, step):
    return round(round(x / step) * step, 9) + 0.0          # + 0.0: no -0.0


def code_range(scope, codes):
    """The lowest and highest code, where a sample is clipped: the driver's, within what the
    codes' type holds."""
    lo, hi = scope.code_range()
    info = np.iinfo(codes.dtype)
    return max(int(lo), int(info.min)), min(int(hi), int(info.max))


def choose_offset(codes, volts_per_code, offset, code_range, volts_per_div):
    """The next offset for traces taken at `offset` (codes as the scope gave them, its lowest and
    highest code in code_range), as a Choice. SetupError when both ends of the window were
    reached."""
    codes = np.asarray(codes)
    lo, hi = code_range
    v = codes.astype(np.float64) * volts_per_code - offset
    clipped_low, clipped_high = int((codes <= lo).sum()), int((codes >= hi).sum())
    v_min, v_max = float(v.min()), float(v.max())
    p_low, p_high = (float(x) for x in np.percentile(v, PERCENTILES))
    median = float(np.median(v))
    up, down = p_high - median, median - p_low
    polarity = 'positive' if up >= down else 'negative'
    ratio = max(up, down) / max(min(up, down), volts_per_code)
    width = (hi - lo) * volts_per_code
    step = volts_per_div * GRID_DIV
    if clipped_low and clipped_high:
        raise SetupError(f'the target\'s traces reach both ends of the window at '
                         f'{volts_per_div:g} V/div ({clipped_low} '
                         f'{"sample" if clipped_low == 1 else "samples"} at the lowest code, '
                         f'{clipped_high} at the highest): set a larger volts per division')
    warning = ''
    if clipped_low:
        new, done = snap(hi * volts_per_code - v_max - MOVE_DIV * volts_per_div, step), False
    elif clipped_high:
        new, done = snap(lo * volts_per_code - v_min + MOVE_DIV * volts_per_div, step), False
    else:
        done = True
        new = (lo + hi) / 2 * volts_per_code - (p_low + p_high) / 2
        # the offsets that keep the lowest and highest samples INSIDE_CODES from the ends
        keep = INSIDE_CODES * volts_per_code
        least, most = lo * volts_per_code - v_min + keep, hi * volts_per_code - v_max - keep
        if least <= most:
            new = min(max(new, least), most)
            fine = snap(new, step)
            if not least <= fine <= most:
                fine = snap(new, volts_per_code)
            new = fine if least <= fine <= most else new
        else:
            new = snap(new, step)
            warning = (f'its lowest and highest samples span {v_max - v_min:.3f} V, the window '
                       f'{width:.3f} V: some samples will clip; set a larger volts per division')
    span = (p_high - p_low) / width
    code_span = (p_high - p_low) / volts_per_code
    if done and not warning and span > FULL:
        warning = (f'the traces fill {span:.0%} of the window: more noise can clip them; a '
                   'larger volts per division leaves room')
    elif done and not warning and code_span < FEW_CODES:
        warning = (f'the traces span only {code_span:.0f} codes: is the pickup, the probe or the '
                   'cable on the board, and any amplifier powered?')
    window = (lo * volts_per_code - new, hi * volts_per_code - new)
    return Choice(new, done, v_min, v_max, p_low, p_high, median, clipped_low, clipped_high,
                  polarity, ratio, span, window, warning)


def capture(scope, fire, timeout):
    """One capture: arm(), fire() (the target's operation, which triggers the scope), wait() and
    read()."""
    scope.arm()
    fire()
    scope.wait(timeout)
    return scope.read()


def capture_traces(scope, fire, n, timeout=2.0, retries=2, resync=None, note=say,
                   settled=False, stopping=None, check=None):
    """n captures of the target (capture()). Unless the scope is `settled`, one capture is
    thrown away first: the first capture after settings are sent can come with no trigger. A
    missed trigger is tried again. A link or block error gets scope.recover() and resync(), and
    one capture thrown away, before the same capture is tried again. Each capture has `retries`
    tries more; then the error goes up. check(trace), when given, runs after each read, and a
    LinkError or CaptureError it raises counts as one of the scope's. stopping(), when given, is
    asked before each capture: True stops with Stopped, so a capture is never cut short."""
    out, points = [], None
    while len(out) < n:
        for attempt in range(retries + 1):
            if stopping is not None and stopping():
                raise Stopped('stopped between two captures')
            try:
                if not settled:
                    capture(scope, fire, timeout)
                    settled = True
                trace = capture(scope, fire, timeout)
                if points is None:
                    points = len(trace.codes)
                if len(trace.codes) != points:
                    raise CaptureError(f'a trace of {len(trace.codes)} points, the first had '
                                       f'{points}: did the timebase or the depth change?')
                if check is not None:
                    check(trace)
                out.append(trace)
                break
            except (LinkError, BlockError) as e:
                if attempt == retries:
                    raise
                note(f'{type(e).__name__}: {e}; recovering, up to a minute if the scope is gone')
                note('scope: ' + scope.recover())
                if resync is not None:
                    resync()
                settled = False
            except CaptureError as e:
                if attempt == retries:
                    raise
                note(f'{e}; again')
    return out


def probe(scope, settings, fire, n=PROBE_TRACES, timeout=2.0, note=say, probes=3, retries=2,
          resync=None, stopping=None, check=None):
    """The settings with the offset that centers the target's traces, and a record of the
    probes. fire() makes the target do its operation once; resync(), stopping() and check() are
    capture_traces()'s. Each probe sends the settings and takes n traces. It leaves the scope
    with its last probe's settings: send the ones returned, and throw away the first capture
    after them."""
    s = replace(settings, offset=0.0)
    record = []
    for _ in range(probes):
        scope.configure(s)
        traces = capture_traces(scope, fire, n, timeout, retries, resync, note,
                                stopping=stopping, check=check)
        codes = np.stack([t.codes for t in traces])
        c = choose_offset(codes, traces[0].volts_per_code, traces[0].volts_offset,
                          code_range(scope, codes), s.volts_per_div)
        # from volts_offset to Settings.offset: they differ if code 0 is not the screen center
        c.offset += s.offset - traces[0].volts_offset
        record.append(dict(c.as_dict(), at=s.offset, traces=len(traces)))
        note(c.describe(s.offset))
        if c.done:
            note(f'auto offset: {c.offset:+g} V, the window {c.window[0]:+.3f} to '
                 f'{c.window[1]:+.3f} V' + (f'; {c.warning}' if c.warning else ''))
            return replace(settings, offset=c.offset), dict(
                offset=c.offset, polarity=c.polarity, ratio=c.ratio, warning=c.warning,
                probes=record)
        s = replace(settings, offset=c.offset)
    raise SetupError(f'the target\'s traces still reach an end of the window after {probes} '
                     f'probes at {settings.volts_per_div:g} V/div: set a larger volts per '
                     'division')
