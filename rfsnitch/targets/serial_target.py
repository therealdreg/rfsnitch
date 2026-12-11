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

"""A target chip behind a USB serial adapter, as an Arduino board has it.

reset() pulses DTR, which resets the chip through the board's auto-reset capacitor or a
straight wire to RESET, and waits for the firmware's banner and prompt: the Arduino bootloader
starts the firmware about 2 s after a reset, and reads what comes before that as its own
commands. On Linux and macOS, opening the port already pulses DTR and resets an Arduino-style
board; the reset() that follows resets it again. A subclass sets BANNER and PROMPT and adds the
target's protocol and its resync().
"""
import errno
import sys
import time

from ..errors import LinkError

TIMEOUT = 4.0               # seconds to wait for the target, a reset's 2 s included
QUIET = 0.02                # seconds: an FTDI adapter can hold a short packet 16 ms
DIALOUT = ('; on Linux, add your user to the dialout group (sudo usermod -aG dialout $USER) and '
           'log in again')


class SerialTarget:
    BANNER = b''            # what the firmware prints once when it starts
    PROMPT = b''            # what it prints when it waits for a line

    def __init__(self, port, baud=38400):
        import serial
        self.port = port
        s = serial.Serial()
        s.port, s.baudrate, s.timeout = port, baud, TIMEOUT
        s.dtr = s.rts = False
        try:
            s.open()
        except OSError as e:                # pyserial's SerialException is an OSError
            hint = DIALOUT if sys.platform.startswith('linux') and e.errno == errno.EACCES else ''
            raise LinkError(f'open {port}: {e}{hint}') from e
        self.serial = s
        self.last_read = 0.0

    def _call(self, f, *args):
        """A pyserial call, its errors as LinkError."""
        try:
            return f(*args)
        except OSError as e:
            raise LinkError(f'{self.port}: {e}') from e

    def write(self, data):
        self._call(self.serial.write, data)

    def read_until(self, expected):
        """What the target sent up to `expected`, or all it sent in TIMEOUT seconds."""
        got = self._call(self.serial.read_until, expected)
        self.last_read = time.monotonic()
        return got

    def flush(self):
        """Throw away what the target sent."""
        self._call(self.serial.reset_input_buffer)

    def check_quiet(self):
        """LinkError when the target sent more than its answer, such as a second answer to a line
        that a stray byte split in two. It looks QUIET seconds or more after the answer, when
        the adapter has passed on what it held."""
        time.sleep(max(0.0, self.last_read + QUIET - time.monotonic()))
        waiting = self._call(getattr, self.serial, 'in_waiting')
        if waiting:
            raise LinkError(f'the target sent {waiting} bytes more than its answer')

    def reset(self):
        """Pulse DTR, which resets the chip, and wait for the firmware's banner and prompt."""
        self._call(setattr, self.serial, 'dtr', True)
        time.sleep(0.01)
        self._call(setattr, self.serial, 'dtr', False)
        self.flush()
        got = self.read_until(self.PROMPT)
        if self.BANNER not in got or not got.endswith(self.PROMPT):
            raise LinkError(f'no {self.BANNER!r} and {self.PROMPT!r} from the target in '
                            f'{TIMEOUT:g} s after a reset (it sent {got[-40:]!r}): check the '
                            "wiring (the adapter's DTR to the chip's RESET, straight or "
                            "through a 100 nF capacitor, its RX to the chip's TX), that the "
                            "firmware is on the chip, and that it is the build for the chip's "
                            f'clock (8 MHz or 16 MHz), at {self.serial.baudrate} baud')

    def resync(self):
        """After a lost answer: bring the line back to the start of a command."""

    def close(self):
        try:
            self.serial.close()
        except OSError:
            pass                            # a port that is gone is closed
