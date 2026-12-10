/*
MIT License - rfsnitch
---------------------------------------------------------------------------
Copyright (c) [2026] by David Reguera Garcia aka Dreg
Copyright (c) [2026] by SKAYARA aka Clara Contreras Nevares
https://github.com/therealdreg/rfsnitch
https://www.rootkit.es
X @therealdreg
dreg@rootkit.es
---------------------------------------------------------------------------
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
*/

/* AES-128 encryption as FIPS 197-upd1 defines it. w is the key schedule, 11 round keys of 16
   bytes, and s the 16-byte state: the plaintext in, the ciphertext out. */
#ifndef AES128_H
#define AES128_H

#include <stdint.h>

#define AES128_KEY_SCHEDULE 176

void aes128_expand_key(const uint8_t key[16], uint8_t w[AES128_KEY_SCHEDULE]);
void aes128_encrypt(const uint8_t w[AES128_KEY_SCHEDULE], uint8_t s[16]);

#endif
