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

"""What spa.py and cpa.py share on the command line: the scope's options, the --save file,
Ctrl+C and the one-line error messages.
"""
import contextlib
import os
import sys

import numpy as np

from .errors import CaptureError

TRIGGER_HINT = ('is the wire from the target\'s trigger pin, PC0 (A0 on an Arduino), on the '
                'scope\'s EXT input, and the trigger level right?')
SCOPE_OPTIONS = ('scope', 'offset', 'channel', 'volts_per_div', 'trigger_level')


def scope_spec(text):
    """auto, a VISA resource, or the scope's LAN address."""
    return text if text.lower() == 'auto' or '::' in text else f'TCPIP0::{text}::INSTR'


def add_scope_options(p, settings):
    """--scope, --offset, --channel, --volts-per-div and --trigger-level. They default to None,
    so that a command can tell whether they were given; defaults() fills them in."""
    p.add_argument('--scope',
                   help="auto (the default) tries the LAN address in RFSNITCH_SCOPE_LAN, then "
                        "USB; or give the scope's LAN address or a VISA resource")
    p.add_argument('--offset', type=float, metavar='VOLTS',
                   help="the scope's offset; by default it is centered on the target's traces")
    p.add_argument('--channel', type=int, metavar='N',
                   help=f'the scope channel of the amplifier (default {settings.channel})')
    p.add_argument('--volts-per-div', type=float, metavar='VOLTS',
                   help=f'the vertical scale of that channel (default {settings.volts_per_div})')
    p.add_argument('--trigger-level', type=float, metavar='VOLTS',
                   help=f'the trigger level on the EXT input (default {settings.trigger_level})')


def defaults(p, a, settings):
    """Fill in the scope options not given, and check them."""
    a.scope = 'auto' if a.scope is None else a.scope
    for name in ('channel', 'volts_per_div', 'trigger_level'):
        if getattr(a, name) is None:
            setattr(a, name, getattr(settings, name))
    if not a.volts_per_div > 0:
        p.error('--volts-per-div: more than 0')


def check_save(p, a):
    """Make the --save file now, empty, so that a bad name or a file already there fails before
    any capture."""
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

    def __init__(self):
        self.pressed = False

    def __call__(self, signum, frame):
        if self.pressed:
            raise KeyboardInterrupt
        self.pressed = True
        print('Ctrl+C: stopping after this capture; Ctrl+C again quits as soon as the scope or '
              'the chip answers', file=sys.stderr, flush=True)

    def stopping(self):
        return self.pressed


def failed(name, e):
    """Print the one-line message of an error and return the exit code, 1."""
    if isinstance(e, ImportError):
        message = f'{e}: pip install -r requirements.txt'
    else:
        message = str(e)
        if isinstance(e, CaptureError) and message.startswith('no trigger'):
            message += f': {TRIGGER_HINT}'
    print(f'{name}: {message}', file=sys.stderr)
    return 1
