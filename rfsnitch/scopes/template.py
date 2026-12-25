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

"""A template for a new scope driver.

Copy this file to <vendor>_<family>.py in this folder, rename the class, fill in each method,
import the class in __init__.py and add it to DRIVERS there, then try it on the target with
spa.py and cpa.py.

The scope has to answer *IDN? over a link that transports.py opens: USB (USBTMC) or the LAN
(VXI-11). One with only a raw socket, or only its maker's library, also needs a transport class
there, used in open_transport(), whose query('*IDN?') returns "maker,model,serial,firmware".
--scope auto looks on those two links only, so name such a scope in --scope, with :: in the name.

What spa.py and cpa.py need from a driver:

- MATCH, so that open_scope() picks the driver for the scope's *IDN? reply, and USB_VIDS, so
  that --scope auto asks the scope over USB. The udev rule that transports.py prints on Linux
  (LINUX_USB) names only Siglent's vendor IDs: add your scope's there.
- configure(settings) with SETTINGS, at the top of rfsnitch/spa.py and rfsnitch/cpa.py: one
  channel, DC at 1 Mohm, the 20 MHz bandwidth limit, a 1X probe, 14000 points and the trigger
  on the EXT input on a rising edge. spa.py takes 2 us/div and the record from 4 us before the
  trigger to 24 us after it, where the 16th character of a password shows at 8 MHz. cpa.py
  takes 5 us/div and the record from 5 us before the trigger to 65 us after it: at 8 MHz the
  first round's 16 S-box loads end about 44 us after the trigger, and most bytes leak more
  later, when the chip stores them and MixColumns reads them again. --channel,
  --volts-per-div, --trigger-level and the offset change the rest. --probe asks for AC
  coupling at 1 Mohm, a probe factor of 10 and 0.1 V/div, and --coax for AC coupling at
  1 Mohm, a probe factor of 1 and 0.02 V/div. Raise SetupError for any of them the scope
  cannot set. A scope that lacks one of these (no 20 MHz limit, no EXT input, another number
  of divisions on its screen) needs SETTINGS changed there, with the record still starting
  before the trigger and reaching 24 us (spa.py) or 65 us (cpa.py) after it. Cut at 44 us,
  our bench's captures gave no AES key in 1000 traces.
- arm(), wait(timeout) and read(), in that order for each capture: the target works between
  arm() and wait().
- code_range(): the lowest and highest code, where a sample is clipped.
- recover() and close(): Scope has them for the transports of transports.py.

parasite_radio.py also calls arm(timeout=SECONDS) and reads self.sample_rate, the samples a
second, which configure() sets. It asks for the settings of settings_for() in rfsnitch/radio.py,
14,000,000 points among them, and sends the X-E's TRMD AUTO when it stops.

What went wrong on the first scope, and is worth checking on yours (siglent_sdsxe.py):

- The flag that says "captured" can come before the capture is ready to read. Read right after
  it, twice: if the two reads differ, wait() has to wait longer or stop the acquisition.
- A setting can be refused with no error, or taken only in some acquisition state (the X-E
  ignores its memory depth while stopped), so configure() reads every setting back.
- A waveform reply has a header, a length and a terminator: check all three, and that nothing
  follows them.
- The first capture after a settings change can come with no trigger.
- A query the scope does not know may never answer: never wait for a reply you have not seen
  come.
- A reply can round what the scope took (the X-E gives three significant digits).
- The points of a trace can differ from the memory depth asked for: at 5 us/div the X-E gives
  17,500 points at 250 MSa/s for 14000. read() returns the points it got, and the attacks take
  the number of points, the sample interval and the trigger's sample index from the first trace
  of a run, and refuse a later trace with another number of points.
- The sign of the trigger delay differs between makers: check where the trigger lands.
- The codes can stop short of what their type holds (the X-E's at -125 and +124).
"""
import numpy as np

from ..errors import BlockError, CaptureError, SetupError  # noqa: F401
from .base import Scope, Trace


class TemplateScope(Scope):
    VENDOR = 'Vendor'
    FAMILY = 'Family of models'
    MATCH = (r'^VENDOR,MODEL\d+,',)              # regular expressions on the *IDN? reply
    # The family's USB vendor IDs, the second field of its USB0::... resource: --scope auto asks
    # only USB instruments with one of these.
    USB_VIDS = ()

    def configure(self, settings):
        """Send each field of `settings` (base.py, Settings) in an acquisition state the scope
        takes them in, read each back, and raise SetupError for any that differs or that the
        scope cannot take. Throw away the first capture if it can come with no trigger. Keep
        the settings in self.settings and return them."""
        raise NotImplementedError

    def arm(self, timeout=2.0):
        """Clear the "captured" flag, arm one single capture, and return only once the scope is
        armed: a trigger right after must be caught. CaptureError if it does not arm in
        `timeout` seconds."""
        raise NotImplementedError

    def wait(self, timeout):
        """Poll until the capture is complete and settled; CaptureError after `timeout` s."""
        raise NotImplementedError

    def read(self):
        """Ask for the waveform of self.settings.channel, check the reply's framing (BlockError
        if it is off), and return a Trace: the codes as int8 (8 bits) or int16 (more), volts per
        code and the offset so that volts = codes * volts_per_code - volts_offset, the sample
        interval, and the trigger's sample index."""
        data = b''
        return Trace(codes=np.frombuffer(data, np.int8), volts_per_code=1.0, volts_offset=0.0,
                     sample_interval=1e-9, trigger_index=0.0)

    def code_range(self):
        """The lowest and highest code this scope gives."""
        return -128, 127
