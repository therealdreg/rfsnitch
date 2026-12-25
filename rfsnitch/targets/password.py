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

"""The password firmware (firmware/password/password.c) over its serial port.

It prints "password" once when it starts, then "pw: ". It reads a line, raises its trigger pin
for a pulse of fixed width, compares the line with its password one character at a time,
stopping at the first wrong one, and answers "OK" or "FAIL" before "pw: " again. It skips empty
lines, so each line sent here starts with a carriage return: if the chip restarts, the next lines
reach the Arduino bootloader, and in a simulation of that bootloader the carriage return kept
lines such as "jd" from erasing flash.
"""
import time

from ..errors import LinkError
from .serial_target import RESTARTED, SerialTarget

MAX_LENGTH = 16             # the firmware takes passwords of 2 to 16 characters


class PasswordTarget(SerialTarget):
    BANNER = b'password'
    PROMPT = b'pw: '
    FIRMWARE = 'the password firmware'

    def attempt(self, text):
        """Send one attempt and return the answer, 'OK' or 'FAIL'."""
        if not text or len(text) > MAX_LENGTH or not text.isascii() or not text.isprintable():
            raise ValueError(f'an attempt is 1 to {MAX_LENGTH} printable ASCII characters')
        self.write(b'\r' + text.encode('ascii') + b'\n')
        got = self.read_until(self.PROMPT)
        if self.BANNER in got:
            raise LinkError(f'the target restarted: after {text!r} it sent {got[-40:]!r}'
                            + RESTARTED)
        if not got.endswith(self.PROMPT):
            raise LinkError(f'the target did not answer {text!r} with its prompt "pw: " (it '
                            f"sent {got[-40:]!r}): does the wire from the adapter's TX reach the "
                            "chip's RX, is the password firmware on the chip, and is this its "
                            'port?')
        lines = got[:-len(self.PROMPT)].split()
        answer = lines[-1].decode('ascii', 'replace') if lines else ''
        if answer not in ('OK', 'FAIL'):
            raise LinkError(f'the target answered {got[-40:]!r} to {text!r}, not OK or FAIL')
        return answer

    def resync(self):
        """Back to the prompt after a lost answer: the carriage return ends any half line, and
        '~', never in the password, brings a FAIL and the prompt. After a half line two answers
        come, a few ms apart, and the second is thrown away. Never a line feed alone: a chip
        still in its Arduino bootloader can take one for a command that writes its flash."""
        self.flush()
        self.write(b'\r~\n')
        got = self.read_until(self.PROMPT)
        if not got.endswith(self.PROMPT):
            raise LinkError(f'the target did not come back with its prompt "pw: " after a lost '
                            f'answer (it sent {got[-40:]!r})')
        time.sleep(0.1)
        self.flush()
