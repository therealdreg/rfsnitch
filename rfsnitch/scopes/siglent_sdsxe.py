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

"""Siglent SDS1000X-E, with the commands of the Digital Oscilloscopes Programming Guide EN02E.

What this driver does because of how these scopes behave, as measured on an SDS1202X-E with
firmware 1.3.28:

- INR? bit 0 (captured) comes before the capture is settled, and a block read right after it can
  come empty or changed. A STOP after bit 0 settles it, so wait() sends one.
- MSIZ (the memory depth) is ignored while the acquisition is stopped, so configure() sends the
  settings in TRMD AUTO.
- The first ARM after the settings change completes a capture with no trigger, so configure()
  takes that capture and throws it away.
- The external trigger input is EX: EXT is ignored with no error. The 20 MHz limit is BWL C1,ON.
- A query it does not take may never answer, so this driver only asks what it has seen answer.
- C1:WF? DAT2 replies DAT2,#9, nine digits with the length, the data, then 0A 0A.
- The codes stop at -125 and +124: a sample there is clipped.
- Volts are codes * VDIV / 25 - OFST. The record is 14 divisions, with the trigger in its middle
  when TRDL is 0, and a positive TRDL moves the trigger toward the end of the record, so the
  driver sends TRDL as minus Settings.trigger_delay.
"""
import re
import time

import numpy as np

from ..errors import BlockError, CaptureError, SetupError
from .base import Scope, Trace

HEADER = re.compile(rb'DAT2,#9(\d{9})')
NUMBER = re.compile(r'([-+]?\d+(?:\.\d*)?(?:[eE][-+]?\d+)?)\s*(?:([kKMG])(?=Sa/s|pts))?')
PREFIX = {'k': 1e3, 'K': 1e3, 'M': 1e6, 'G': 1e9}
CODES_PER_DIV = 25
# the depths with one channel on (MSIZ 7K, 70K, 700K and 7M are the two channel ones)
DEPTHS = {14000: '14K', 140000: '140K', 1400000: '1.4M', 14000000: '14M'}


def value(reply):
    """The last number in a reply, times its k, M or G when "Sa/s" or "pts" follows it."""
    found = NUMBER.findall(reply)
    if not found:
        raise BlockError(f'no number in the reply {reply!r}')
    num, prefix = found[-1]
    return float(num) * PREFIX.get(prefix, 1.0)


def reply_step(reply):
    """How far a setting may be from the number of its reply and still be what was sent: half
    a unit of the reply's last digit in E notation (the X-E gives three significant digits, so a
    value sent with more comes back rounded), and 0 for a whole number or a zero."""
    num, prefix = NUMBER.findall(reply)[-1]
    mantissa, e, exponent = num.lower().partition('e')
    if not e or float(mantissa) == 0:
        return 0.0
    decimals = len(mantissa.partition('.')[2])
    return 0.5 * 10.0 ** (int(exponent) - decimals) * PREFIX.get(prefix, 1.0)


def eng(seconds):
    """Seconds the way TDIV and TRDL take them: 200US, 1MS, 5NS, 1S."""
    if seconds == 0:
        return '0S'
    for unit, scale in (('S', 1.0), ('MS', 1e-3), ('US', 1e-6), ('NS', 1e-9)):
        if abs(seconds) >= scale or unit == 'NS':
            return f'{seconds / scale:g}{unit}'


class SiglentSDSXE(Scope):
    VENDOR = 'Siglent'
    FAMILY = 'SDS1000X-E'                # only the SDS1202X-E, firmware 1.3.28, was tested
    MATCH = (r'^Siglent Technologies,SDS1\d{3}X-E,',)
    USB_VIDS = (0xF4EC, 0xF4ED)          # Siglent's two USB vendor IDs

    def __init__(self, transport, identity):
        super().__init__(transport, identity)
        self.channels = 4 if re.search(r'SDS\d\d\d4', identity.model) else 2
        self.write('CHDR OFF')

    def _source(self, s):
        src = {'EXT': 'EX'}.get(s.trigger_source.upper(), s.trigger_source.upper())
        ext = ['EX'] if self.channels == 2 else []
        if src not in [f'C{c}' for c in range(1, self.channels + 1)] + ext:
            why = ' or EXT' if ext else f'; the {self.identity.model} has no EXT input'
            raise SetupError(f'trigger source {s.trigger_source!r}: C1 to C{self.channels}{why}')
        return src

    def _commands(self, s):
        ch = f'C{s.channel}'
        if not 1 <= s.channel <= self.channels:
            raise SetupError(f'channel {s.channel}: this scope has {self.channels}')
        if s.points not in DEPTHS:
            raise SetupError(f'{s.points} points: the X-E takes {sorted(DEPTHS)} with one channel')
        if s.impedance != 1e6:
            raise SetupError('the X-E inputs are 1 Mohm only')
        cpl = {'DC': 'D1M', 'AC': 'A1M'}.get(s.coupling.upper())
        if cpl is None:
            raise SetupError(f'coupling {s.coupling!r}: DC or AC')
        slope = {'rise': 'POS', 'fall': 'NEG'}.get(s.trigger_slope)
        if slope is None:
            raise SetupError(f'trigger slope {s.trigger_slope!r}: rise or fall')
        bwl = {0.0: 'OFF', 20e6: 'ON'}.get(float(s.bandwidth_limit))
        if bwl is None:
            raise SetupError(f'a bandwidth limit of {s.bandwidth_limit:g} Hz: the X-E has 20 MHz '
                             'only (0 or 20e6)')
        src = self._source(s)
        cmds = ['CHDR OFF']
        cmds += [f'C{c}:TRA {"ON" if c == s.channel else "OFF"}'
                 for c in range(1, self.channels + 1)]
        # <source>:TRSL and <source>:TRLV make that source the trigger source, so all three go
        # for the same source
        cmds += [f'{ch}:CPL {cpl}', f'BWL {ch},{bwl}', f'{ch}:ATTN {s.probe:g}',
                 f'{ch}:VDIV {s.volts_per_div:g}V',
                 f'{ch}:OFST {s.offset:g}V', f'TDIV {eng(s.time_per_div)}',
                 f'TRDL {eng(-s.trigger_delay)}', f'MSIZ {DEPTHS[s.points]}', 'ACQW SAMPLING',
                 f'TRSE EDGE,SR,{src},HT,OFF', f'{src}:TRSL {slope}',
                 f'{src}:TRLV {s.trigger_level:g}V', 'WFSU SP,0,NP,0,FP,0']
        return ch, cmds

    def configure(self, settings):
        ch, cmds = self._commands(settings)
        self.write('TRMD AUTO')
        for cmd in cmds:
            self.write(cmd)
            if cmd.startswith('MSIZ'):
                time.sleep(0.5)
        self.write('TRMD SINGLE')
        src = self._source(settings)
        tra = [f'C{c}:TRA?' for c in range(1, self.channels + 1)]
        back = {q: self.query(q) for q in [f'{ch}:ATTN?', f'{ch}:VDIV?', f'{ch}:OFST?', 'TDIV?',
                                           'TRDL?', 'MSIZ?', 'SARA?', 'TRMD?', f'{ch}:CPL?',
                                           'BWL?', 'TRSE?', f'{src}:TRSL?', f'{src}:TRLV?'] + tra}
        wrong = []
        for q, want in ((f'{ch}:ATTN?', settings.probe), (f'{ch}:VDIV?', settings.volts_per_div),
                        (f'{ch}:OFST?', settings.offset), ('TDIV?', settings.time_per_div),
                        ('TRDL?', -settings.trigger_delay),
                        (f'{src}:TRLV?', settings.trigger_level)):
            got = value(back[q])
            if not abs(got - want) <= reply_step(back[q]) + 1e-6 * max(abs(want), 1e-9) + 1e-12:
                wrong.append(f'{q} {back[q]}, sent {want:g}')
        words = {
            'MSIZ?': DEPTHS[settings.points],
            f'{ch}:CPL?': {'DC': 'D1M', 'AC': 'A1M'}[settings.coupling.upper()],
            f'{src}:TRSL?': {'rise': 'POS', 'fall': 'NEG'}[settings.trigger_slope],
        }
        words.update({q: 'ON' if q == f'{ch}:TRA?' else 'OFF' for q in tra})
        for q, want in words.items():
            if back[q].strip().upper() != want:
                wrong.append(f'{q} {back[q]}, sent {want}')
        bwl = [x.strip().upper() for x in back['BWL?'].split(',')]          # C1,ON,C2,OFF
        want = 'ON' if settings.bandwidth_limit else 'OFF'
        if dict(zip(bwl[0::2], bwl[1::2])).get(ch) != want:
            wrong.append(f"BWL? {back['BWL?']}, sent {ch},{want}")
        trse = [x.strip().upper() for x in back['TRSE?'].split(',')]
        if trse[:3] != ['EDGE', 'SR', src]:
            wrong.append(f"TRSE? {back['TRSE?']}, sent EDGE,SR,{src}")
        if back['TRMD?'].strip().upper() not in ('SINGLE', 'STOP'):
            wrong.append(f"TRMD? {back['TRMD?']}, sent SINGLE")
        if wrong:
            raise SetupError('the scope did not take ' + '; '.join(wrong))
        self._take_pending_capture()
        self.sample_rate = value(back['SARA?'])
        self.settings = settings
        return settings

    def _take_pending_capture(self, timeout=1.0):
        """The capture with no trigger that the first ARM after the settings completes."""
        self.query('INR?')
        self.write('ARM')
        end = time.perf_counter() + timeout
        while time.perf_counter() < end and not int(value(self.query('INR?'))) & 1:
            pass
        self.write('STOP')

    def arm(self, timeout=2.0, tries=3):
        """ARM, then INR? until bit 13 (armed); reading INR? clears it. A bit 0 (captured) that
        comes before bit 13 is a capture the target did not cause, since it has not worked yet:
        STOP and ARM again, up to `tries` times."""
        for _ in range(tries):
            self.query('INR?')
            self.write('ARM')
            self.armed_at = time.perf_counter()
            while True:
                v = int(value(self.query('INR?')))
                if v & 1:
                    break
                if v & (1 << 13):
                    return
                if time.perf_counter() - self.armed_at > timeout:
                    raise CaptureError(f'the scope did not arm in {timeout:g} s (the last INR? '
                                       f'{v})')
            self.write('STOP')
        raise CaptureError(f'the scope triggered {tries} times in a row before the target ran: '
                           'is the trigger level right?')

    def wait(self, timeout):
        """INR? until bit 0 (captured), then STOP, which settles the capture."""
        while True:
            if int(value(self.query('INR?'))) & 1:
                self.write('STOP')
                return
            if time.perf_counter() - self.armed_at > timeout:
                self.write('STOP')
                raise CaptureError(f'no trigger in {timeout:g} s')
            time.sleep(0.001)

    def block(self):
        """The data bytes of a C1:WF? DAT2 reply, after checking its header, its length and the
        0A 0A after it."""
        t = self.transport
        t.write(f'C{self.settings.channel}:WF? DAT2')
        head, end = t.read_exact(16)
        m = HEADER.fullmatch(head)
        if not m or end:
            more = 0 if end else t.drain()
            raise BlockError(f'the reply starts {head!r}, not DAT2,#9 and nine digits '
                             f'({more} more bytes thrown away)')
        n = int(m.group(1))
        data, end = t.read_exact(n) if n else (b'', None)
        if end:
            raise BlockError(f'the message ended right after the {n} data bytes, without 0A 0A')
        tail = t.read_tail()
        if tail != b'\n\n':
            if tail.startswith(b'\n\n'):
                raise BlockError(f'{len(tail) - 2} more bytes after 0A 0A: {tail[2:26]!r}')
            raise BlockError(f'after the {n} data bytes comes {tail[:24]!r}, not 0A 0A '
                             f'({t.drain()} more bytes thrown away)')
        return data

    def read(self):
        data = self.block()
        if not data:
            raise CaptureError('an empty capture')
        s = self.settings
        dt = 1.0 / self.sample_rate
        return Trace(codes=np.frombuffer(data, np.int8),
                     volts_per_code=s.volts_per_div / CODES_PER_DIV, volts_offset=s.offset,
                     sample_interval=dt, trigger_index=len(data) / 2 - s.trigger_delay / dt)

    def code_range(self):
        return -125, 124
