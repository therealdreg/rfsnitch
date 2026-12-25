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

"""The AES firmware (firmware/aes/aes.c) over its serial port.

It prints "aes" once when it starts, then "pt: ". It reads a line of 32 hexadecimal digits, the
plaintext, raises its trigger pin for a pulse of fixed width, encrypts the plaintext with AES-128
under its built-in key, and answers with the ciphertext, 32 lowercase hexadecimal digits, before
"pt: " again. Any other line gets "ERR". It skips empty lines, so each line sent here starts with
a carriage return, as the password target's do.
"""
import re
import time

from ..errors import LinkError
from .serial_target import RESTARTED, SerialTarget

CIPHERTEXT = re.compile(rb'[0-9a-f]{32}')


class AesTarget(SerialTarget):
    BANNER = b'aes'
    PROMPT = b'pt: '
    FIRMWARE = 'the AES firmware'
    LOAD = '"Load the AES firmware"'

    def encrypt(self, plaintext):
        """Send a 16-byte plaintext and return the chip's ciphertext, 16 bytes."""
        if len(plaintext) != 16:
            raise ValueError('a plaintext is 16 bytes')
        line = plaintext.hex()
        self.write(b'\r' + line.encode('ascii') + b'\n')
        got = self.read_until(self.PROMPT)
        if self.BANNER in got:
            raise LinkError(f'the target restarted: after {line} it sent {got[-40:]!r}'
                            + RESTARTED)
        if not got.endswith(self.PROMPT):
            raise LinkError(f'the target did not answer {line} with its prompt "pt: " (it sent '
                            f"{got[-40:]!r}): does the wire from the adapter's TX reach the "
                            "chip's RX, is the AES firmware on the chip, and is this its port?")
        answer = got[:-len(self.PROMPT)].strip()
        if answer == b'ERR':
            raise LinkError(f'the target answered ERR to {line}: a line it got was not 32 '
                            'hexadecimal digits, so a byte was lost, added or changed on the '
                            'serial line')
        if not CIPHERTEXT.fullmatch(answer):
            raise LinkError(f'the target answered {got[-40:]!r} to {line}, not 32 hexadecimal '
                            'digits')
        return bytes.fromhex(answer.decode('ascii'))

    def resync(self):
        """Back to the prompt after a lost answer, as PasswordTarget.resync() does: the carriage
        return ends any half line, and a plaintext of 32 zeros brings an answer and the prompt.
        After a half line two answers come, a few ms apart, and the second is thrown away."""
        self.flush()
        self.write(b'\r' + b'0' * 32 + b'\n')
        got = self.read_until(self.PROMPT)
        if not got.endswith(self.PROMPT):
            raise LinkError(f'the target did not come back with its prompt "pt: " after a lost '
                            f'answer (it sent {got[-40:]!r})')
        time.sleep(0.1)
        self.flush()
