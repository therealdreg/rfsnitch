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

"""What every scope driver provides, and the types it trades in.

A driver is a subclass of Scope for one family of scopes. It gets an open transport and the
scope's identity; template.py lists what spa.py, cpa.py and parasite_radio.py need from it.
"""
import re
from dataclasses import dataclass

import numpy as np

from ..errors import RfsnitchError


@dataclass(frozen=True)
class Identity:
    vendor: str
    model: str
    serial: str
    firmware: str

    @classmethod
    def parse(cls, idn):
        parts = [p.strip() for p in idn.strip().split(',')]
        parts += [''] * (4 - len(parts))
        return cls(*parts[:4])


@dataclass(frozen=True)
class Settings:
    """What a capture needs. Volts are at the probe tip, after the probe factor. A positive
    trigger_delay puts the center of the record after the trigger, so the trace shows more of
    what follows it: the trigger sits trigger_delay / sample_interval samples before the middle
    of the trace."""
    channel: int
    coupling: str                 # 'DC' or 'AC'
    impedance: float              # ohms: 1e6, or 50 where the scope has it
    bandwidth_limit: float        # Hz: 0 for the full bandwidth, 20e6 for a 20 MHz limit
    probe: float                  # the probe's attenuation, as its switch says
    volts_per_div: float
    offset: float                 # volts added before the ADC: the screen center is at -offset
    time_per_div: float           # seconds
    points: int                   # the memory depth asked for
    trigger_source: str           # 'C1' to 'C4', 'EXT'
    trigger_slope: str            # 'rise' or 'fall'
    trigger_level: float          # volts; with EXT, at that input, whatever probe says
    trigger_delay: float          # seconds from the trigger to the center of the record


@dataclass
class Trace:
    """One capture: the codes as they came, and how to turn them into volts."""
    codes: np.ndarray             # int8 on an 8-bit scope, int16 above
    volts_per_code: float
    volts_offset: float           # volts = codes * volts_per_code - volts_offset
    sample_interval: float        # seconds between two samples
    trigger_index: float          # the sample of the trigger instant

    def volts(self):
        return self.codes.astype(np.float64) * self.volts_per_code - self.volts_offset


class Scope:
    """One family of scopes. A subclass sets the class attributes and the methods below."""
    VENDOR = ''
    FAMILY = ''
    MATCH = ()                    # regular expressions on the *IDN? reply
    USB_VIDS = ()                 # USB vendor IDs of the family: --scope auto asks only these

    def __init__(self, transport, identity):
        self.transport = transport
        self.identity = identity
        self.settings = None      # the last Settings that configure() took

    @classmethod
    def matches(cls, idn):
        return any(re.search(p, idn) for p in cls.MATCH)

    def configure(self, settings):
        """Send the settings, read every one back, keep them in self.settings and return them.
        Raises SetupError when the scope kept another value or cannot take one."""
        raise NotImplementedError

    def arm(self, timeout=2.0):
        """Return once the scope is armed and a trigger from now on is caught: the attack makes
        the target work right after. CaptureError if it does not arm in `timeout` seconds."""
        raise NotImplementedError

    def wait(self, timeout):
        """Return when the capture is complete and settled; raise CaptureError after `timeout`
        seconds."""
        raise NotImplementedError

    def read(self):
        """The capture, as a Trace."""
        raise NotImplementedError

    def code_range(self):
        """The lowest and highest ADC code, where a sample is clipped."""
        raise NotImplementedError

    def recover(self):
        """After a failure: clear the link, reopen it if that is not enough, and send the last
        settings again. Returns what it did, for the log."""
        what = [self.transport.clear()]
        try:
            self.transport.drain()
            if self.settings is not None:
                self.configure(self.settings)
            return '; '.join(what + ['settings sent again'])
        except RfsnitchError as e:
            what.append(f'still failing ({e}), reopening')
        self.transport.reopen()
        if self.settings is not None:
            self.configure(self.settings)
        return '; '.join(what + ['reopened, settings sent again'])

    def query(self, cmd):
        return self.transport.query(cmd)

    def write(self, cmd):
        self.transport.write(cmd)

    def close(self):
        self.transport.close()
