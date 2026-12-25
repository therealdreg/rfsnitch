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
board; the reset() that follows resets it again. A subclass sets BANNER, PROMPT and FIRMWARE
(and LOAD, when another section of the README loads its firmware) and adds the target's
protocol and its resync().
"""
import errno
import sys
import time

from ..errors import LinkError

try:
    from termios import error as TermiosError
except ImportError:         # Windows has no termios
    TermiosError = OSError

TIMEOUT = 4.0               # seconds to wait for the target, a reset's 2 s included
QUIET = 0.02                # seconds: an FTDI adapter can hold a short packet 16 ms
RESTARTED = ('; did its supply dip? T.VCC must read 3.0 V or more (3.8 V at 16 MHz), and each '
             'ground clip must be on GND ("The probes" in the README)')
DIALOUT = ('; on Linux, add your user to the dialout group (sudo usermod -aG dialout $USER; on '
           'Arch Linux that group is uucp) and log in again')


def open_hint(port, e):
    """What to check when pyserial cannot open the port. Windows gives no errno: there a port
    that another program has open fails with PermissionError in the text."""
    if sys.platform.startswith('linux') and e.errno == errno.EACCES:
        return DIALOUT
    if e.errno in (errno.EAGAIN, errno.EBUSY) or 'PermissionError' in str(e):
        return '; is another program, such as miniterm, using it? Close that program first'
    return (f'; is the serial adapter plugged in, and is {port} its port? "Load the firmware" '
            'in the README says how to find it')


class SerialTarget:
    BANNER = b''            # what the firmware prints once when it starts
    PROMPT = b''            # what it prints when it waits for a line
    FIRMWARE = 'the firmware'           # for the messages: the firmware to load,
    LOAD = '"Load the firmware"'        # and the README's section that loads it

    def __init__(self, port, baud=38400):
        import serial
        self.port = port
        s = serial.Serial()
        s.port, s.baudrate, s.timeout = port, baud, TIMEOUT
        s.dtr = s.rts = False
        # Linux and macOS let two programs open a port, and each then gets part of what the
        # chip sends: this makes the open fail while miniterm has the port, as on Windows
        s.exclusive = True
        try:
            s.open()
        except OSError as e:                # pyserial's SerialException is an OSError
            raise LinkError(f'open {port}: {e}{open_hint(port, e)}') from e
        self.serial = s
        self.last_read = 0.0

    def _call(self, f, *args):
        """A pyserial call, its errors as LinkError. On Linux and macOS, pyserial's
        reset_input_buffer() fails with termios.error, which is not an OSError."""
        try:
            return f(*args)
        except (OSError, TermiosError) as e:
            raise LinkError(f'{self.port}: {e}: is the serial adapter still plugged in?') from e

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
            for other in SerialTarget.__subclasses__():
                if other.BANNER and other.BANNER in got and got.endswith(other.PROMPT):
                    raise LinkError(f'the chip runs {other.FIRMWARE}: load {self.FIRMWARE} as '
                                    f'{self.LOAD} in the README says')
            raise LinkError(f'no {self.BANNER!r} and {self.PROMPT!r} from the target in '
                            f'{TIMEOUT:g} s after a reset (it sent {got[-40:]!r}): check that '
                            f"{self.port} is the serial adapter's port, the wiring (the "
                            "adapter's DTR to the chip's RESET, straight or through a 100 nF "
                            f"capacitor, its RX to the chip's TX), that {self.FIRMWARE} is on "
                            "the chip, and that it is the build for the chip's clock (8 MHz or "
                            f'16 MHz), at {self.serial.baudrate} baud')

    def resync(self):
        """After a lost answer: bring the line back to the start of a command."""

    def close(self):
        try:
            self.serial.close()
        except OSError:
            pass                            # a port that is gone is closed
