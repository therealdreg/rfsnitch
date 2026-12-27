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

"""Draw one position of a run that spa.py saved with --save.

  python plot_spa.py run.npz 0

draws position 0, the first character, into run_position0.png. It needs matplotlib, which is not
in requirements.txt: "See your own traces" in the README says how to install it.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import numpy as np
    from matplotlib.figure import Figure

    from rfsnitch.cli import failed
    from rfsnitch.spa import REFERENCE, SCORE_WINDOW
except ImportError as e:
    sys.exit(f'plot_spa: {e}: use the venv\'s Python and install matplotlib in it, as '
             '"See your own traces" in the README says')

# what this program reads from the file; save() in rfsnitch/spa.py says what each one is
FIELDS = ('password', 'alphabet', 'sample_rate', 'trigger_index', 'start', 'reference',
          'candidates')


def load(path):
    """The FIELDS of a file that spa.py --save wrote, by name."""
    with open(path, 'rb') as f:
        try:
            saved = np.load(f)
            return {name: saved[name] for name in FIELDS}
        except Exception as e:          # np.load() fails in many ways on other files
            raise ValueError(f'no traces of spa.py in {path}: is it a file that spa.py --save '
                             'wrote?') from e


def draw(run, password, position, picture):
    """Draw each candidate of a position minus the reference, in mV, into the file picture."""
    start, rate = run['start'][position], run['sample_rate']
    scored = slice(start, start + round(SCORE_WINDOW * rate))   # the 8 us that spa.py adds up
    reference = run['reference'][position][scored]
    times = (start + np.arange(len(reference)) - run['trigger_index']) / rate * 1e6     # us
    figure = Figure(figsize=(11, 4.4), layout='constrained')
    axes = figure.subplots()
    for character, trace in zip(str(run['alphabet']), run['candidates'][position]):
        difference = (trace[scored] - reference) * 1000         # mV
        if character == password[position]:
            axes.plot(times, difference, color='tab:red', linewidth=1.3, zorder=3)  # on top
        else:
            axes.plot(times, difference, color='darkgray', linewidth=0.7)
    axes.set_title(f'Position {position}: {password[position]!r}, which spa.py took, in red, the '
                   'other 35 in gray, each minus the reference '
                   f'{password[:position] + REFERENCE!r}')
    axes.set_xlabel('Time from the trigger (\N{MICRO SIGN}s)')
    axes.set_ylabel('Candidate minus reference (mV)')
    axes.grid(alpha=0.3)
    figure.savefig(picture, dpi=110)


def main(argv=None):
    p = argparse.ArgumentParser(description='Draw one position of a run that spa.py saved, into '
                                            'a .png picture next to its file.')
    p.add_argument('file', metavar='FILE', help='the .npz file that spa.py wrote with --save')
    p.add_argument('position', metavar='POSITION', type=int,
                   help='0 for the first character, 1 for the second, and so on')
    a = p.parse_args(argv)
    picture = f'{os.path.splitext(a.file)[0]}_position{a.position}.png'
    try:
        run = load(a.file)
        password = str(run['password'])         # the characters that spa.py took
        if not 0 <= a.position < len(password):
            took = (f'{password!r} in that run, and its first character is position 0'
                    if password else 'no character in that run')
            raise ValueError(f'{a.file} has no position {a.position}: spa.py took {took}')
        draw(run, password, a.position, picture)
    except (OSError, ValueError) as e:
        return failed('plot_spa', e)
    print(f'{picture}: {password[a.position]!r} in red, the other 35 candidates in gray')
    return 0


if __name__ == '__main__':
    sys.exit(main())
