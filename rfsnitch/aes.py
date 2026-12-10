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

"""AES-128 encryption as FIPS 197-upd1 defines it, in plain Python.

The CPA's model is HW[SBOX[x]]: SBOX is the S-box, built from its definition (the inverse in
GF(2^8), then the affine map), and HW the Hamming weight of each byte, its number of 1 bits.
cpa.py checks the key it finds with encrypt(): the key must turn a plaintext into the
ciphertext the chip answered.
"""
RCON = (0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36)
# MIXCOLUMNS() (FIPS 197-upd1, 5.1.3): each column of the state times this matrix
MIX = ((2, 3, 1, 1), (1, 2, 3, 1), (1, 1, 2, 3), (3, 1, 1, 2))


def _xtime(a):
    """XTIMES(a) of FIPS 197-upd1, 4.2: a times {02} in GF(2^8)."""
    return ((a << 1) ^ 0x1B) & 0xFF if a & 0x80 else a << 1


def _multiply(a, b):
    """a times b in GF(2^8): the sum of a times each power of {02} in b."""
    product = 0
    while b:
        if b & 1:
            product ^= a
        a = _xtime(a)
        b >>= 1
    return product


def _inverse(b):
    """b^254, the inverse of b in GF(2^8) (FIPS 197-upd1, 4.4), and 0 for 0 as SBOX() wants."""
    result, power, exponent = 1, b, 254
    while exponent:
        if exponent & 1:
            result = _multiply(result, power)
        power = _multiply(power, power)
        exponent >>= 1
    return result


def _affine(b):
    """The affine map of SBOX() (FIPS 197-upd1, 5.1.1): bit i of the result is bits i, i + 4,
    i + 5, i + 6 and i + 7 (mod 8) of b and bit i of {63}, XORed together."""
    out = 0
    for i in range(8):
        bit = 0x63 >> i
        for j in (i, i + 4, i + 5, i + 6, i + 7):
            bit ^= b >> (j % 8)
        out |= (bit & 1) << i
    return out


SBOX = bytes(_affine(_inverse(b)) for b in range(256))
HW = bytes(bin(i).count('1') for i in range(256))


def expand_key(key):
    """KEYEXPANSION() of FIPS 197-upd1, 5.2: the 11 round keys of a 16-byte key, 16 bytes each."""
    if len(key) != 16:
        raise ValueError('AES-128 takes a 16-byte key')
    w = [list(key[i:i + 4]) for i in range(0, 16, 4)]
    for i in range(4, 44):
        t = list(w[i - 1])
        if i % 4 == 0:
            t = [SBOX[b] for b in t[1:] + t[:1]]
            t[0] ^= RCON[i // 4 - 1]
        w.append([a ^ b for a, b in zip(w[i - 4], t)])
    return [bytes(sum(w[4 * r:4 * r + 4], [])) for r in range(11)]


def _mix(row, column):
    """One byte of MIXCOLUMNS(): a row of MIX times a column of the state, in GF(2^8)."""
    out = 0
    for m, b in zip(row, column):
        out ^= _multiply(m, b)
    return out


def encrypt(key, plaintext):
    """One 16-byte block under a 16-byte key. The state is column major, as FIPS 197-upd1 lays
    it out: byte i is in row i % 4 of column i // 4."""
    if len(plaintext) != 16:
        raise ValueError('AES encrypts 16-byte blocks')
    rk = expand_key(key)
    s = [a ^ b for a, b in zip(plaintext, rk[0])]
    for r in range(1, 11):
        s = [SBOX[b] for b in s]                                            # SubBytes
        s = [s[(i % 4) + 4 * (((i // 4) + (i % 4)) % 4)] for i in range(16)]    # ShiftRows
        if r != 10:
            s = [_mix(row, s[4 * c:4 * c + 4]) for c in range(4) for row in MIX]   # MixColumns
        s = [a ^ b for a, b in zip(s, rk[r])]                               # AddRoundKey
    return bytes(s)
