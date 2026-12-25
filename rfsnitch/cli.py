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

"""What spa.py and cpa.py share on the command line: the scope's options, --low-pass, the --save
file, Ctrl+C and the one-line error messages.
"""
import contextlib
import math
import os
import sys
from dataclasses import replace

import numpy as np

from .errors import CaptureError
from .traces import LOW_PASS_HZ

TRIGGER_HINT = ('is the wire from the target\'s trigger pin, PC0 (A0 on an Arduino), on the '
                'scope\'s EXT input, and the trigger level right?')
SCOPE_OPTIONS = ('scope', 'offset', 'channel', 'volts_per_div', 'trigger_level', 'probe', 'coax')
# AC coupling keeps the pin's steady 3 V out; at 0.05 V a division a few samples clipped
PROBE_SETTINGS = dict(coupling='AC', probe=10.0, volts_per_div=0.1)
# The same pin through a coax cable, at 1X: at 0.02 V a division some samples clipped in a few of
# our runs at 8 MHz; at 16 MHz, or with the README's LED blinking, we used 0.05
COAX_SETTINGS = dict(coupling='AC', probe=1.0, volts_per_div=0.02)


def scope_spec(text):
    """auto, a VISA resource, or the scope's LAN address."""
    return text if text.lower() == 'auto' or '::' in text else f'TCPIP0::{text}::INSTR'


def add_scope_options(p, settings):
    """--scope, --offset, --probe, --coax, --channel, --volts-per-div and --trigger-level. They
    default to None, so that a command can tell whether they were given; defaults() fills them
    in."""
    p.add_argument('--scope',
                   help="auto (the default) tries the LAN address in RFSNITCH_SCOPE_LAN, then "
                        "USB; or give the scope's LAN address or a VISA resource")
    p.add_argument('--offset', type=float, metavar='VOLTS',
                   help="the scope's offset; by default it is centered on the target's traces")
    p.add_argument('--probe', action='store_true', default=None,
                   help="a 10X probe on the chip's VCC pin in place of the transformer and the "
                        f"amplifier: {PROBE_SETTINGS['coupling']} coupling, "
                        f"{PROBE_SETTINGS['probe']:g}X and {PROBE_SETTINGS['volts_per_div']:g} V "
                        'a division')
    p.add_argument('--coax', action='store_true', default=None,
                   help="a coax cable from the chip's VCC pin in place of the transformer and "
                        "the amplifier, such as from either of the Notduino's SMA connectors with "
                        'a jumper on pins 2 and 4 of JP2, and no 50 ohm terminator: '
                        f"{COAX_SETTINGS['coupling']} coupling, "
                        f"{COAX_SETTINGS['probe']:g}X and {COAX_SETTINGS['volts_per_div']:g} V "
                        'a division')
    p.add_argument('--channel', type=int, metavar='N',
                   help=f'the scope channel of the amplifier, the probe or the cable (default '
                        f'{settings.channel})')
    p.add_argument('--volts-per-div', type=float, metavar='VOLTS',
                   help=f'the vertical scale of that channel (default {settings.volts_per_div}, '
                        f"{PROBE_SETTINGS['volts_per_div']:g} with --probe, "
                        f"{COAX_SETTINGS['volts_per_div']:g} with --coax)")
    p.add_argument('--trigger-level', type=float, metavar='VOLTS',
                   help=f'the trigger level on the EXT input (default {settings.trigger_level})')


def add_low_pass_option(p, refused=('--raw',)):
    """--low-pass, which a command refuses with each option of refused, as its help says."""
    p.add_argument('--low-pass', action='store_true',
                   help=f'also weaken what is faster than {LOW_PASS_HZ / 1e6:g} MHz, such as the '
                        f'radio stations a probe picks up; not with {" or ".join(refused)}')


def defaults(p, a, settings):
    """Fill in the scope options not given, check them, and return the settings to capture
    with, the offset aside: the command's own, changed by PROBE_SETTINGS with --probe or by
    COAX_SETTINGS with --coax, and the channel, volts per division and trigger level given."""
    if a.probe and a.coax:
        p.error('--probe and --coax: one or the other')
    base = settings
    if a.probe:
        base = replace(settings, **PROBE_SETTINGS)
    elif a.coax:
        base = replace(settings, **COAX_SETTINGS)
    a.scope = 'auto' if a.scope is None else a.scope
    for name in ('channel', 'volts_per_div', 'trigger_level'):
        if getattr(a, name) is None:
            setattr(a, name, getattr(base, name))
    if not (a.volts_per_div > 0 and math.isfinite(a.volts_per_div)):
        p.error('--volts-per-div: a number more than 0')
    for name in ('offset', 'trigger_level'):
        value = getattr(a, name)
        if value is not None and not math.isfinite(value):
            p.error(f'--{name.replace("_", "-")}: a number of volts')
    return replace(base, channel=a.channel, volts_per_div=a.volts_per_div,
                   trigger_level=a.trigger_level)


def check_save(p, a):
    """Make the --save file now, empty, so that a bad name or a file already there fails before
    any capture."""
    if not a.save:
        p.error('--save: a file name')
    if os.path.basename(a.save) in ('', '.', '..'):
        p.error(f'--save {a.save}: a folder; add a file name, such as '
                f'{os.path.join(a.save, "run.npz")}')
    if not a.save.endswith('.npz'):
        a.save += '.npz'
    try:
        open(a.save, 'xb').close()
    except (OSError, ValueError) as e:
        p.error(f'--save: {e}')


def write_npz(path, **arrays):
    """np.savez into a new file next to path, then over path, so that a save cut short leaves
    the last whole file. Windows refuses to replace a file that another program has open, such
    as a notebook plotting it: then the arrays go straight into path."""
    part = path + '.part'
    try:
        with open(part, 'wb') as f:
            np.savez(f, **arrays)
        try:
            os.replace(part, path)
        except PermissionError:
            np.savez(path, **arrays)
            os.remove(part)
    except BaseException:
        with contextlib.suppress(OSError):
            os.remove(part)
        raise


class CtrlC:
    """The SIGINT handler of a run: the first Ctrl+C stops it after the capture in progress, the
    second quits as soon as the scope or the chip answers."""

    def __init__(self, waits_on='the scope or the chip'):
        self.pressed = False
        self.waits_on = waits_on    # named in the message: what a second Ctrl+C waits for

    def __call__(self, signum, frame):
        if self.pressed:
            raise KeyboardInterrupt
        self.pressed = True
        print('Ctrl+C: stopping after this capture; Ctrl+C again quits as soon as '
              f'{self.waits_on} answers', file=sys.stderr, flush=True)

    def stopping(self):
        return self.pressed


def failed(name, e):
    """Print the one-line message of an error and return the exit code, 1."""
    if isinstance(e, ImportError):
        message = (f'{e}: use the venv\'s Python, set up as '
                   '"Install the Python packages" in the README says')
    else:
        message = str(e)
        if isinstance(e, CaptureError) and message.startswith('no trigger'):
            message += f': {TRIGGER_HINT}'
    print(f'{name}: {message}', file=sys.stderr)
    return 1
