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

"""The scope drivers, and open_scope() to get the right one for a scope."""
import re

from ..errors import NotSupported
from ..transports import open_transport
from .base import Identity, Scope, Settings, Trace  # noqa: F401
from .siglent_sdsxe import SiglentSDSXE

# The drivers, in the order they are tried. A new scope: its driver in a file of this folder
# (template.py shows how), imported above and named here.
DRIVERS = (SiglentSDSXE,)
IDN = re.compile(r'^[\x20-\x7e]+,[\x20-\x7e]+,[\x20-\x7e]*,[\x20-\x7e]*$')


def driver_for(idn):
    """The first driver whose MATCH fits the *IDN? reply, or None."""
    for cls in DRIVERS:
        if cls.matches(idn):
            return cls
    return None


def open_scope(spec, timeout=20.0):
    """Open `spec`, a VISA resource or 'auto', ask *IDN? and return the driver for it. 'auto'
    takes the resource findscope.find_scope() finds and prints what did not answer on the way
    and the link it took."""
    if spec.lower() == 'auto':
        from ..findscope import find_scope
        found = find_scope()
        for t in found.tried:
            print(f'tried: {t}', flush=True)
        print(found.line(), flush=True)
        spec = found.resource
    else:                       # an address where nothing answers fails within 1.5 s
        from ..findscope import check_lan
        check_lan(spec)
    transport = open_transport(spec, timeout)
    try:
        idn = transport.query('*IDN?')
        if not IDN.match(idn):
            # the rest of a reply a run before left unread: throw it away and ask again
            transport.drain(1.0)
            idn = transport.query('*IDN?')
        cls = driver_for(idn)
        if cls is None:
            known = ', '.join(f'{c.VENDOR} {c.FAMILY}' for c in DRIVERS)
            raise NotSupported(f'no driver for {idn!r}. The drivers: {known}. '
                               'rfsnitch/scopes/template.py shows how to write one.')
        return cls(transport, Identity.parse(idn))
    except Exception:
        transport.close()
        raise
