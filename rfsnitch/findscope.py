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

"""Find the scope for --scope auto: on the LAN when it answers there, over USB otherwise.

  python findscope.py [--lan ADDRESS[,ADDRESS...]]

find_scope() returns a VISA resource that a driver of this package matches, and how it found it.
In this order:

1. RFSNITCH_SCOPE, when it is set and not auto: that resource as it is, nothing asked.
2. The LAN: each address in RFSNITCH_SCOPE_LAN (or --lan), comma separated. A TCP connection to
   its port 111, the VXI-11 portmapper, within 1.5 s, then *IDN? over TCPIP0::ADDRESS::INSTR,
   taken only when a driver matches the reply. With no address given, the LAN is not tried.
3. USB: the USBTMC devices whose vendor ID a driver declares in USB_VIDS, each asked *IDN?. A
   USB device of any other vendor is not opened, not even to read its serial number. With two
   scopes there it stops and names both: give --scope one of them.
"""
import argparse
import os
import socket
import sys
from dataclasses import dataclass, field

from . import transports
from .errors import LinkError
from .scopes import DRIVERS, IDN, driver_for

PORTMAPPER = 111
LAN_TIMEOUT = 1.5           # seconds for the TCP connection to port 111
IDN_TIMEOUT = 5.0           # seconds to open a resource and for its *IDN?
HINT = ('Is the scope on and its cable in? On the LAN, give its address: spa.py or cpa.py '
        '--scope, findscope.py --lan or RFSNITCH_SCOPE_LAN. Over USB on Windows, the scope '
        'needs the WinUSB driver.')


@dataclass
class Found:
    resource: str
    link: str                   # 'LAN', 'USB' or 'RFSNITCH_SCOPE'
    idn: str = ''
    tried: list = field(default_factory=list)   # what did not answer on the way

    def line(self):
        """One line: the model, the link and the resource."""
        parts = [p.strip() for p in self.idn.split(',')]
        model = ' '.join(p for p in (parts[0], parts[1] if len(parts) > 1 else '') if p)
        how = {'LAN': 'over the LAN', 'USB': 'over USB'}.get(self.link, f'from {self.link}')
        return f'scope: {model or "as given"} {how} ({self.resource})'


def usb_vid(resource):
    """The vendor ID of a USB resource (USB0::62701::60986::SERIAL::0::INSTR, or with 0xF4ED),
    or None for any other resource."""
    parts = resource.split('::')
    if len(parts) < 3 or not parts[0].upper().startswith('USB'):
        return None
    x = parts[1].strip()
    try:
        return int(x, 16) if x.lower().startswith('0x') else int(x, 10)
    except ValueError:
        return None


def list_usb(vids, find=None, interfaces=None):
    """The USBTMC resources of the USB devices whose vendor ID is in vids, and what could not be
    read: (resources, problems). LinkError when there is no USB listing at all (no pyusb, no
    libusb), with its reason.

    It runs pyvisa-py's own USB finder with the vendor ID checked first, so a device of another
    vendor is never opened. A device whose serial number cannot be read is reported and skipped.
    pyvisa's list_resources() is not used: pyvisa-py runs the listing of every kind of session
    for it, a LAN broadcast among them. find and interfaces replace pyvisa-py's functions for a
    test."""
    if find is None or interfaces is None:
        try:
            from pyvisa_py.protocols import usbtmc, usbutil
        except ImportError as e:
            raise LinkError(f'no USB listing ({type(e).__name__}: {e}): {transports.PIP}') from e
        find = find or usbtmc.find_tmc_devices
        interfaces = interfaces or (lambda dev: usbutil.find_interfaces(
            dev, bInterfaceClass=0xFE, bInterfaceSubClass=3))
    transports.bundled_libusb_first()
    try:
        devices = list(find(custom_match=lambda dev: dev.idVendor in vids))
    except Exception as e:                    # no libusb, or no access to the USB devices
        raise LinkError(f'no USB listing ({type(e).__name__}: {e})') from e
    out, problems = [], []
    for dev in devices:
        try:
            number = interfaces(dev)[0].index
        except (IndexError, AttributeError):
            number = 0
        try:
            serial = dev.serial_number
        except Exception as e:
            problems.append(f'USB0::{dev.idVendor}::{dev.idProduct}::?: its serial number did '
                            f'not read ({type(e).__name__}: {e})')
            continue
        out.append(f'USB0::{dev.idVendor}::{dev.idProduct}::{serial}::{number}::INSTR')
    return out, problems


def lan_hosts(env):
    return [h.strip() for h in env.get('RFSNITCH_SCOPE_LAN', '').split(',') if h.strip()]


def _why(e):
    if isinstance(e, socket.timeout):
        return f'no answer in {LAN_TIMEOUT:g} s'
    if isinstance(e, ConnectionRefusedError):
        return 'refused'
    return f'{type(e).__name__}: {e}'


def _idn(resource, open_transport):
    """*IDN? as open_scope() asks it: a reply that is not one is drained and asked again."""
    t = open_transport(resource, IDN_TIMEOUT)
    try:
        idn = t.query('*IDN?')
        if not IDN.match(idn):
            t.drain(1.0)
            idn = t.query('*IDN?')
        return idn
    finally:
        t.close()


def find_scope(env=None, connect=None, open_transport=None, usb_resources=None):
    """The scope's resource, as a Found, in the order of the module's docstring. LinkError when
    there is none, or two on USB. connect, open_transport and usb_resources replace
    socket.create_connection, transports.open_transport and list_usb for a test."""
    env = os.environ if env is None else env
    connect = connect or socket.create_connection
    open_transport = open_transport or transports.open_transport
    usb_resources = usb_resources or list_usb
    forced = env.get('RFSNITCH_SCOPE', '').strip()
    if forced and forced.lower() != 'auto':
        return Found(forced, 'RFSNITCH_SCOPE')
    tried = []
    for host in lan_hosts(env):
        try:
            connect((host, PORTMAPPER), timeout=LAN_TIMEOUT).close()
        except OSError as e:
            tried.append(f'{host}: port {PORTMAPPER}, {_why(e)}')
            continue
        resource = f'TCPIP0::{host}::INSTR'
        try:
            idn = _idn(resource, open_transport)
        except Exception as e:
            tried.append(f'{resource}: *IDN? failed ({type(e).__name__}: {e})')
            continue
        if driver_for(idn) is None:
            tried.append(f'{resource}: {idn!r}, which no driver matches')
            continue
        return Found(resource, 'LAN', idn, tried)
    vids = {v for cls in DRIVERS for v in cls.USB_VIDS}
    try:
        listed, problems = usb_resources(vids)
        tried.extend(problems)
    except LinkError as e:
        listed = None
        tried.append(f'USB: {e}')
    found, others = {}, []
    for r in listed or []:
        if usb_vid(r) not in vids:
            others.append(r)
            continue
        try:
            idn = _idn(r, open_transport)
        except Exception as e:
            tried.append(f'{r}: *IDN? failed ({type(e).__name__}: {e})')
            continue
        if driver_for(idn) is None:
            tried.append(f'{r}: {idn!r}, which no driver matches')
            continue
        found.setdefault(idn, r)                 # one scope listed twice counts once
    if others:
        tried.append('not asked, no driver has their vendor ID: ' + ', '.join(others))
    if listed == []:
        tried.append('USB: no USBTMC device of a vendor ID a driver declares')
    if len(found) > 1:
        raise LinkError('more than one scope over USB: '
                        + '; '.join(f'{r} ({i})' for i, r in found.items())
                        + '. Give --scope the one to use')
    if found:
        idn, r = next(iter(found.items()))
        return Found(r, 'USB', idn, tried)
    raise LinkError('no scope found: ' + '; '.join(tried) + '. ' + HINT + transports.usb_hint())


def main(argv=None):
    p = argparse.ArgumentParser(description='Find the scope as spa.py and cpa.py --scope auto '
                                            'do.')
    p.add_argument('--lan', metavar='ADDRESSES',
                   help='the LAN addresses to try first, comma separated (by default those in '
                        'RFSNITCH_SCOPE_LAN)')
    a = p.parse_args(argv)
    env = dict(os.environ)
    if a.lan is not None:
        env['RFSNITCH_SCOPE_LAN'] = a.lan
    try:
        f = find_scope(env)
    except LinkError as e:
        print(f'findscope: {e}', file=sys.stderr)
        return 1
    for t in f.tried:
        print(f'tried: {t}')
    print(f.line())
    return 0
