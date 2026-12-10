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

"""The errors rfsnitch raises."""


class RfsnitchError(Exception):
    """The base of every error raised here."""


class LinkError(RfsnitchError):
    """A link failed: a timeout, a closed connection, a USB error, a target that does not
    answer."""


class BlockError(RfsnitchError):
    """A waveform reply does not follow the protocol: its header, length or terminator."""


class CaptureError(RfsnitchError):
    """The scope did not capture: no trigger in time, an empty or unsettled capture."""


class SetupError(CaptureError):
    """The scope kept another value than the one sent, or cannot take a setting."""


class NotSupported(RfsnitchError):
    """The driver, or this scope, cannot do it."""


class Stopped(RfsnitchError):
    """Ctrl+C: the run stopped between two captures."""
