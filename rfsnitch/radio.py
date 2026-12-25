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

"""The parasite radio: an FM station that the probe's long ground lead picks up as noise, heard
from the oscilloscope's own samples.

The scope takes long records with no bandwidth limit at a sample rate below the station's
frequency, so the station shows up folded down to a lower frequency, as any signal faster than
half the sample rate does. Each record is cut down to the station's channel, demodulated as FM,
filtered to 15 kHz with broadcast FM's de-emphasis and played, while the next one comes in. The
records are the longest the scope holds, 14 million samples: on the SDS1202X-E at 0.2 s a
division that is 2.8 s of audio at 5 MSa/s. A slower time base gives longer pieces with more
noise, a faster one shorter pieces with less.
"""
import argparse
import contextlib
import io
import math
import os
import queue
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import wave

import numpy as np

from .cli import CtrlC, failed, scope_spec
from .errors import CaptureError, LinkError, RfsnitchError
from .scopes import open_scope
from .scopes.base import Settings

DEVIATION = 75e3                # broadcast FM's largest frequency swing
HALF_CHANNEL = 120e3
AUDIO_RATE = 48000
PILOT = 19e3                    # the tone that marks a stereo station
# pilot_db() under this is noise: in records at 0.02 s to 0.5 s a division, noise alone read up to
# 13 dB and the 87.8 MHz station of our records 37 dB to 71 dB
NOISE_DB = 20
FM_CHANNELS = np.arange(876, 1080) * 1e5   # 87.6 MHz to 107.9 MHz, 100 kHz apart
STATION_MHZ = (30.0, 300.0)     # --station: ITU band 8, VHF, where FM broadcasting is
POINTS = 14_000_000


def folded(station, rate):
    """Where a station at `station` Hz shows up in samples taken `rate` times a second, and
    whether its spectrum comes mirrored there."""
    f = station % rate
    return (rate - f, True) if f > rate / 2 else (f, False)


def fits(station, rate):
    """Whether the station's channel lands whole between 0 Hz and half the sample rate."""
    return HALF_CHANNEL < folded(station, rate)[0] < rate / 2 - HALF_CHANNEL


def channel(spectrum, rate, n, station):
    """The station's channel around 0 Hz, complex, from the rfft of a record of n samples, and
    its sample rate. None when it does not fit."""
    if not fits(station, rate):
        return None, 0.0
    step = rate / n
    at, mirrored = folded(station, rate)
    c, h = round(at / step), round(HALF_CHANNEL / step)
    if mirrored:
        # reversed, bin c lands where ifftshift() puts 0 Hz, as it does without the mirror
        band = np.conj(spectrum[c - h + 1:c + h + 1][::-1])
    else:
        band = spectrum[c - h:c + h]
    return np.fft.ifft(np.fft.ifftshift(band)), len(band) * step


def demodulate(signal_, rate):
    """The instantaneous frequency of a complex signal, in Hz: the phase step into each sample,
    the first sample taking the second one's, so that the length and the sample rate stay as
    they are."""
    step = np.angle(signal_[1:] * np.conj(signal_[:-1]))
    return np.concatenate([step[:1], step]) * rate / (2 * np.pi)


def pilot_db(mpx, rate):
    """The 19 kHz pilot's strongest bin over the median bin from 17 kHz to 21 kHz, in dB: a clear
    line means a real stereo station, well demodulated. The bins narrow as the record grows, so
    at the same sample rate a station reads about 10 dB more in a record ten times longer."""
    spectrum = np.abs(np.fft.rfft(mpx * np.hanning(len(mpx))))
    f = np.fft.rfftfreq(len(mpx), 1 / rate)
    line = np.abs(f - PILOT) < 50
    near = np.abs(f - PILOT) < 2e3
    floor = np.median(spectrum[near])
    return float(20 * np.log10(spectrum[line].max() / floor)) if floor > 0 else 0.0


def audio(mpx, rate, deemphasis):
    """15 kHz of audio at AUDIO_RATE, de-emphasized as broadcast FM wants, from -1 to 1."""
    spectrum = np.fft.rfft(mpx - mpx.mean())
    f = np.fft.rfftfreq(len(mpx), 1 / rate)
    spectrum /= 1 + 2j * np.pi * f * deemphasis
    spectrum[f > 15e3] = 0
    n = round(len(mpx) * AUDIO_RATE / rate)
    out = np.fft.irfft(spectrum[:n // 2 + 1], n) * n / len(mpx)
    k = min(AUDIO_RATE // 200, len(out) // 2)          # 5 ms fades, or half a short piece
    if k:
        fade = np.linspace(0.0, 1.0, k)
        out[:k] *= fade
        out[-k:] *= fade[::-1]
    return np.clip(out / DEVIATION, -1.0, 1.0)


def aliases(station, rate):
    """The broadcast channels that fold onto the same frequency as `station` at this sample
    rate: the samples cannot tell them apart."""
    at = folded(station, rate)[0]
    return [f for f in FM_CHANNELS if abs(folded(f, rate)[0] - at) < 1e3]


def named(station, rate):
    """The station with every channel it cannot be told from: 87.8 or 92.2 or ... MHz."""
    return ' or '.join(f'{f / 1e6:.1f}' for f in aliases(station, rate) or [station]) + ' MHz'


def stations(spectrum, rate, n):
    """Each place where broadcast channels fold at this sample rate, once, as its lowest channel
    that fits, with how clear the pilot stands there, the clearest first. Channels that fold
    onto the same place cannot be told apart: aliases() lists them."""
    found, seen = [], []
    for f in FM_CHANNELS:
        at = folded(f, rate)[0]
        if not fits(f, rate) or any(abs(at - s) < 1e3 for s in seen):
            continue
        seen.append(at)
        signal_, srate = channel(spectrum, rate, n, f)
        found.append((pilot_db(demodulate(signal_, srate), srate), f))
    return sorted(found, key=lambda x: x[0], reverse=True)


def pcm16(pcm):
    return (pcm * 32767).astype('<i2').tobytes()


def wav_bytes(pcm):
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(AUDIO_RATE)
        w.writeframes(pcm16(pcm))
    return buf.getvalue()


class Speaker:
    """Plays each piece of audio while the next record comes in: winsound on Windows, aplay on
    Linux, afplay on macOS. A player that fails leaves its error in `error`."""

    def __init__(self):
        self.thread = self.error = None
        self.player = None
        if sys.platform != 'win32':
            self.player = shutil.which('aplay') or shutil.which('afplay')
        self.works = sys.platform == 'win32' or self.player is not None

    def _play(self, data):
        try:
            if sys.platform == 'win32':
                import winsound
                winsound.PlaySound(data, winsound.SND_MEMORY | winsound.SND_NODEFAULT)
                return
            fd, path = tempfile.mkstemp(suffix='.wav')
            try:
                with os.fdopen(fd, 'wb') as f:
                    f.write(data)
                # a session of its own keeps Ctrl+C from the player, as on Windows: aplay
                # stopped by it can end with code 1, read below as a failure
                done = subprocess.run([self.player, path], stdout=subprocess.DEVNULL,
                                      stderr=subprocess.PIPE, check=False,
                                      start_new_session=True)
            finally:
                os.remove(path)
            if done.returncode > 0:         # below 0: stopped by a signal
                why = done.stderr.decode(errors='replace').strip().splitlines()
                raise OSError(f'{os.path.basename(self.player)} ended with code '
                              f'{done.returncode}' + (f': {why[-1]}' if why else ''))
        except Exception as e:
            self.error = e

    def play(self, pcm):
        self.wait()
        self.thread = threading.Thread(target=self._play, args=(wav_bytes(pcm),), daemon=True)
        self.thread.start()

    def wait(self):
        if self.thread:
            self.thread.join()


def settings_for(a):
    return Settings(channel=a.channel, coupling='AC', impedance=1e6, bandwidth_limit=0.0,
                    probe=10.0, volts_per_div=a.volts_per_div, offset=0.0,
                    time_per_div=a.time_per_div, points=POINTS,
                    trigger_source=f'C{a.channel}', trigger_slope='rise', trigger_level=0.0,
                    trigger_delay=0.0)


class Listener:
    """Turns each record into audio, in a thread of its own, while the next one comes in."""

    def __init__(self, a, rate, station, speaker, out):
        self.a, self.rate, self.station = a, rate, station
        self.name = None if station is None else f'{station / 1e6:g} MHz'
        self.speaker, self.out = speaker, out
        self.records = queue.Queue(maxsize=1)
        self.lock = threading.Lock()            # stop() against a write to out
        self.error = None
        self.quit = False
        self.done = 0
        self.noise_said = False
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def put(self, samples):
        if self.error:
            raise self.error
        self.records.put(samples)

    def close(self):
        """Wait until the records put are heard and written, and raise the thread's error."""
        self.records.put(None)
        self.thread.join()
        if self.speaker:
            self.speaker.wait()
            self._speaker_failed()
        if self.error and not self.quit:
            raise self.error

    def stop(self):
        """Quit now, as on a second Ctrl+C: the records queued are dropped, and nothing more is
        played or written, so that out can be closed."""
        with self.lock:
            self.quit = True
            self.speaker = self.out = None
        with contextlib.suppress(queue.Empty):
            while True:
                self.records.get_nowait()
        with contextlib.suppress(queue.Full):
            self.records.put_nowait(None)

    def _speaker_failed(self):
        """Say once that the sound does not play, and go on without it."""
        if self.speaker and self.speaker.error:
            print(f'parasite_radio: no sound: {self.speaker.error}', file=sys.stderr, flush=True)
            self.speaker = None

    def _run(self):
        while (samples := self.records.get()) is not None:
            if self.error or self.quit:
                continue
            try:
                self._listen(samples)
            except Exception as e:
                self.error = e

    def _listen(self, samples):
        spectrum = np.fft.rfft(samples - samples.mean())
        if self.station is None:
            found = stations(spectrum, self.rate, len(samples))
            if not found:
                raise ValueError(f'no FM channel fits at {self.rate / 1e6:g} MSa/s: try a '
                                 'faster --time-per-div')
            print('the clearest stereo pilots: ' + ', '.join(
                f'{named(f, self.rate)} {db:.0f} dB' for db, f in found[:5]), flush=True)
            self.station = found[0][1]
            self.name = named(self.station, self.rate)
        signal_, srate = channel(spectrum, self.rate, len(samples), self.station)
        if signal_ is None:
            raise ValueError(f'{self.station / 1e6:g} MHz folds too close to 0 Hz or to half '
                             f'the sample rate, {self.rate / 2e6:g} MHz')
        mpx = demodulate(signal_, srate)
        pcm = audio(mpx, srate, self.a.deemphasis * 1e-6)
        db = pilot_db(mpx, srate)
        self.done += 1
        print(f'record {self.done}: {self.name}, '
              f'{len(pcm) / AUDIO_RATE * 1e3:.0f} ms of audio, the stereo pilot '
              f'{db:.0f} dB above the rest', flush=True)
        if db < NOISE_DB and not self.noise_said:
            self.noise_said = True
            print(f'parasite_radio: the stereo pilot reads under {NOISE_DB} dB, as noise alone '
                  'does: is the probe\'s long ground lead hanging, and is the station strong where '
                  'you are? A mono station has no pilot', file=sys.stderr, flush=True)
        speaker = self.speaker
        if speaker:
            speaker.wait()
            self._speaker_failed()
            if self.speaker:
                speaker.play(pcm)
        with self.lock:
            if self.out:
                self.out.writeframes(pcm16(pcm))


def main(argv=None):
    p = argparse.ArgumentParser(
        description='Listen to an FM station that the probe\'s ground lead picks up, from the '
                    'oscilloscope\'s own samples.')
    p.add_argument('--scope', default='auto',
                   help="auto (the default) tries the LAN address in RFSNITCH_SCOPE_LAN, then "
                        "USB; or give the scope's LAN address or a VISA resource. Over USB a "
                        'record can take many seconds to come in')
    p.add_argument('--channel', type=int, default=1, metavar='N',
                   help='the channel of the 10X probe (default 1)')
    p.add_argument('--volts-per-div', type=float, default=0.02, metavar='VOLTS',
                   help='its vertical scale at the probe tip (default 0.02)')
    p.add_argument('--time-per-div', type=float, default=0.2, metavar='SECONDS',
                   help='the time base (default 0.2): slower gives longer pieces of audio with '
                        'more noise')
    p.add_argument('--station', type=float, metavar='MHZ',
                   help='the station, in MHz; by default the clearest stereo station of the '
                        'first record')
    p.add_argument('--records', type=int, default=0, metavar='N',
                   help='stop after N records (default 0: until Ctrl+C)')
    p.add_argument('--wav', metavar='FILE', help='also write all the audio to this WAV file')
    p.add_argument('--silent', action='store_true', help='play nothing')
    p.add_argument('--deemphasis', type=int, choices=(50, 75), default=50, metavar='MICROSECONDS',
                   help='the pre-emphasis time constant in microseconds: 50 (the default), as '
                        'in Europe, or 75, as in the United States')
    a = p.parse_args(argv)
    for name in ('volts_per_div', 'time_per_div'):
        value = getattr(a, name)
        if not (value > 0 and math.isfinite(value)):
            p.error(f'--{name.replace("_", "-")}: a number more than 0')
    # pilot_db() looks within 50 Hz of 19 kHz: a record of 14 ms or more has a bin there
    if a.time_per_div < 0.001:
        p.error('--time-per-div: 0.001 or more, for pieces of 14 ms or longer')
    if a.records < 0:
        p.error('--records: 0 or more')
    if a.wav == '':
        p.error('--wav: a file name')
    if a.station is not None and not STATION_MHZ[0] <= a.station <= STATION_MHZ[1]:
        p.error(f'--station: the station\'s frequency in MHz, {STATION_MHZ[0]:g} to '
                f'{STATION_MHZ[1]:g}, such as 87.8')
    station = None if a.station is None else a.station * 1e6
    ctrl_c = CtrlC('the scope')
    old_handler = signal.signal(signal.SIGINT, ctrl_c)
    speaker = None if a.silent else Speaker()
    if speaker and not speaker.works:
        print('parasite_radio: no player found, aplay or afplay (on Linux aplay comes with '
              'alsa-utils): ' + (f'the sound goes only to {a.wav}' if a.wav else
                                 'add --wav FILE to keep the sound'), file=sys.stderr)
        speaker = None
    scope = out = listener = None
    cut = False                         # a read cut by a second Ctrl+C, or a link that failed
    try:
        scope = open_scope(scope_spec(a.scope))
        scope.configure(settings_for(a))
        rate = scope.sample_rate
        if station is not None and not fits(station, rate):
            raise ValueError(f'{station / 1e6:g} MHz folds too close to 0 Hz or to half the '
                             f'sample rate at {rate / 1e6:g} MSa/s: try another '
                             '--time-per-div')
        if station is None and not any(fits(f, rate) for f in FM_CHANNELS):
            raise ValueError(f'no FM channel fits at {rate / 1e6:g} MSa/s: try a faster '
                             '--time-per-div')
        if a.wav:
            out = wave.open(a.wav, 'wb')
            out.setnchannels(1)
            out.setsampwidth(2)
            out.setframerate(AUDIO_RATE)
        listener = Listener(a, rate, station, speaker, out)
        try:
            record = 14 * a.time_per_div
            taken = 0
            if getattr(scope.transport, 'is_usb', False):
                # 14,000,000 samples came in over USB in 3.4 s on one day and in 19 s on another,
                # over the LAN in 2.4 s
                share = min(rate * record, POINTS) / POINTS
                print(f'over USB each record of {record:g} s can take {19 * share:.0f} s to come '
                      f'in; over the LAN it takes about {2.4 * share:.1f} s, set up as '
                      '"Let Python reach the oscilloscope" in the README says', flush=True)
            while not ctrl_c.stopping() and (a.records == 0 or taken < a.records):
                scope.arm(timeout=record + 2.0)
                scope.wait(2 * record + 5.0)
                listener.put(scope.read().codes.astype(np.float32))
                taken += 1
        except KeyboardInterrupt:
            listener.stop()
            raise
        finally:
            listener.close()            # what came in is heard and written
        return 0
    except KeyboardInterrupt:
        cut = True
        print('stopped')
        return 130
    except CaptureError as e:
        hint = (f': the radio triggers on its own channel, C{a.channel}, at 0 V'
                if str(e).startswith('no trigger') else '')
        print(f'parasite_radio: {e}{hint}', file=sys.stderr)
        return 1
    except (ImportError, RfsnitchError, ValueError, OSError) as e:
        # a write on a VXI-11 link that died, the scope off or its LAN cable out, waits 21 s
        cut = isinstance(e, LinkError)
        return failed('parasite_radio', e)
    finally:
        if listener is not None:
            listener.stop()             # nothing is written to out after this
        if scope is not None:
            # a dead VXI-11 link takes 5 s to close: Ctrl+C meanwhile gives no traceback
            with contextlib.suppress(KeyboardInterrupt):
                if not cut:             # after a cut read or a failed link, close only
                    with contextlib.suppress(RfsnitchError):
                        scope.write('TRMD AUTO')
                scope.close()
        if out is not None:
            out.close()
        if speaker is not None and sys.platform != 'win32':
            # the player is in a session of its own, so Ctrl+C does not stop it: wait until the
            # piece in progress ends and its temporary file is gone; one more Ctrl+C stops waiting
            with contextlib.suppress(KeyboardInterrupt):
                speaker.wait()
        signal.signal(signal.SIGINT, old_handler)
