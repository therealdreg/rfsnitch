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

"""Bytes to and from a scope through pyvisa-py: USB (USBTMC) and the LAN (VXI-11).

A transport gives write(), query(), read_line(), read_exact(n), read_tail(), drain(), clear(),
reopen() and close(). read_exact(n) returns the bytes and `end`: True when the message ended
with the last byte, None when the transport cannot tell: pyvisa-py marks every USB read as the
end of a message, and its VXI-11 read says "max count" when the last byte asked for came with
the end. read_tail() reads what follows a data block with one request larger than the bytes due,
which USBTMC and VXI-11 cut at the end of the message.

On the LAN only VXI-11 (TCPIP0::<address>::INSTR): the X-E's raw SCPI socket, port 5025, drops
commands that arrive while the scope is busy, with no error.
"""
import os
import sys
import time

from .errors import BlockError, LinkError, NotSupported

CHUNK = 1 << 20
# how long reopen() tries: our X-E's USB dropped in a run and was back within 10 s
REOPEN_SECONDS = 15
PIP = 'use the venv\'s Python, set up as "Install the Python packages" in the README says'
# f4ec and f4ed are Siglent's two USB vendor IDs
LINUX_USB = ('On Linux, opening the scope over USB as a normal user needs a udev rule: put '
             'SUBSYSTEM=="usb", ATTR{idVendor}=="f4ec", MODE="0666" and the same line with f4ed '
             'in /etc/udev/rules.d/60-siglent.rules, run sudo udevadm control --reload-rules, '
             'and plug the scope in again.')
LAN = ('Is the scope on, with its LAN cable in the router this PC is on, and is that the address '
       'it shows? "Let Python reach the oscilloscope" in the README says where to find it.')
# seconds to open, as in findscope.py: pyvisa-py waits them all when nothing answers on the LAN
OPEN_TIMEOUT = 5.0


def usb_hint():
    """' ' and LINUX_USB on Linux, else ''."""
    return ' ' + LINUX_USB if sys.platform.startswith('linux') else ''


def bundled_libusb_first():
    """Make pyusb use the libusb of libusb-package, when it is installed. On Windows its
    libusb-1.0.dll goes first on this process's PATH: pyusb takes the first libusb it finds, and
    an older libusb0.dll in System32 sees no device on the WinUSB driver. On every system its
    backend is loaded too, which pyusb keeps for every search after; Linux and macOS without a
    libusb of their own need it (macOS was not tested). Returns the library's path, or None."""
    try:
        import libusb_package
    except ImportError:
        return None
    dll = libusb_package.find_library('libusb-1.0')
    if os.name == 'nt' and dll:
        folder = os.path.dirname(dll)
        if not os.environ.get('PATH', '').startswith(folder + os.pathsep):
            os.environ['PATH'] = folder + os.pathsep + os.environ.get('PATH', '')
    libusb_package.get_libusb1_backend()
    return dll


class VisaTransport:
    """A pyvisa-py session. Reads go through visalib.read, which returns the status with the
    bytes: on VXI-11 it tells whether the message ended."""

    def __init__(self, resource, timeout=20.0):
        if resource.upper().endswith('::SOCKET'):
            raise NotSupported(f'{resource}: a raw socket; over the LAN use VXI-11, '
                               'TCPIP0::<address>::INSTR')
        import pyvisa
        from pyvisa import constants
        self.constants = constants
        self.resource, self.timeout = resource, timeout
        self.is_usb = resource.upper().startswith('USB')
        if self.is_usb:
            bundled_libusb_first()
        try:
            self.rm = pyvisa.ResourceManager('@py')
        except Exception as e:
            raise LinkError(f'no pyvisa-py ({type(e).__name__}: {e}): {PIP}') from e
        self.inst = None
        self.open()

    def open(self):
        try:
            inst = self.rm.open_resource(self.resource,
                                         open_timeout=int(min(self.timeout, OPEN_TIMEOUT) * 1000))
            inst.timeout = int(self.timeout * 1000)
            inst.chunk_size = CHUNK
            inst.write_termination = '\n'
            inst.read_termination = None
        except Exception as e:
            hint = usb_hint() if self.is_usb else ' ' + LAN
            raise LinkError(f'open {self.resource}: {type(e).__name__}: {e}{hint}') from e
        self.inst = inst

    def close(self):
        if self.inst is not None:
            try:
                self.inst.close()
            except Exception:
                pass
            self.inst = None

    def reopen(self):
        """close(), then open() 2 s after each failure until REOPEN_SECONDS have passed; on the
        LAN an open where nothing answers waits OPEN_TIMEOUT. A scope that does not come back
        gets its cable named: the link worked before, so the udev rule would not help."""
        start = time.monotonic()
        self.close()
        end = time.monotonic() + REOPEN_SECONDS
        while True:
            time.sleep(2)
            try:
                return self.open()
            except LinkError as e:
                if time.monotonic() < end:
                    continue
                cause = e.__cause__ or e
                link = 'USB' if self.is_usb else 'LAN'
                raise LinkError(f'the scope stopped answering, and {self.resource} did not open '
                                f'again in {time.monotonic() - start:.0f} s '
                                f'({type(cause).__name__}: {cause}): '
                                f'check that the scope is on and its {link} cable plugged in, '
                                'then run the command again') from cause

    def write(self, cmd):
        try:
            self.inst.write(cmd)
        except Exception as e:
            raise LinkError(f'write {cmd!r}: {type(e).__name__}: {e}') from e

    def query(self, cmd):
        self.write(cmd)
        return self.read_line()

    def _read(self, n):
        try:
            with self.inst.ignore_warning(self.constants.StatusCode.success_max_count_read):
                data, status = self.inst.visalib.read(self.inst.session, n)
        except Exception as e:
            raise LinkError(f'read: {type(e).__name__}: {e}') from e
        # VI_SUCCESS on VXI-11: the message ended with these bytes
        return bytes(data), True if not self.is_usb and int(status) == 0 else None

    def read_tail(self, n=2):
        out = bytearray()
        while len(out) < n:
            data, end = self._read(CHUNK)
            out += data
            if end:
                break
        return bytes(out)

    def read_exact(self, n):
        out, end = bytearray(), None
        while len(out) < n:
            data, end = self._read(min(CHUNK, n - len(out)))
            out += data
            if end and len(out) < n:
                raise BlockError(f'the message ended after {len(out)} of {n} bytes, '
                                 f'its last ones {bytes(out[-24:])!r}')
        return bytes(out), end

    def read_line(self):
        out = bytearray()
        while True:
            data, end = self._read(CHUNK)
            out += data
            if end or out.endswith(b'\n'):
                return bytes(out).decode('ascii', 'replace').strip()

    def drain(self, quiet=0.5):
        """Read until the message ends or nothing comes for `quiet` seconds."""
        if self.inst is None:
            return 0
        got = 0
        try:
            self.inst.timeout = int(quiet * 1000)
            while True:
                data, end = self._read(CHUNK)
                got += len(data)
                if end:
                    break
        except LinkError:
            pass
        finally:
            try:
                self.inst.timeout = int(self.timeout * 1000)
            except Exception:
                pass
        return got

    def clear(self):
        if self.is_usb:
            return 'no device clear over USB'  # pyvisa-py 0.8.1 has none
        try:
            self.inst.clear()
            return 'device clear done'
        except Exception as e:
            return f'device clear failed: {type(e).__name__}: {e}'


def open_transport(resource, timeout=20.0):
    """A transport for the VISA resource `resource`."""
    return VisaTransport(resource, timeout)
