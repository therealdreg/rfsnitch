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

/* The target of the CPA lesson: AES-128 with a key built in. Over the UART at 38400 8N1 it
   prints "aes" once and then "pt: ". It reads a line (read_line() in board.h) of 32 hexadecimal
   digits, the plaintext, encrypts it and answers with the ciphertext in 32 hexadecimal digits,
   then prints "pt: " again. Empty lines are skipped and any other line gets "ERR". */

/* Before the headers, so that no macro of theirs can change the key's spelling. */
#ifndef KEY
#define KEY dr3gcl4-40c3-key
#endif
#define STR_(x) #x
#define STR(x) STR_(x)

static const char key[] = STR(KEY);
_Static_assert(sizeof(key) == 17, "KEY: 16 characters");

#include "../common/board.h"
#include "aes128.h"

static uint8_t round_keys[AES128_KEY_SCHEDULE];
static char line[34];

static int8_t hex_value(char c)
{
    if (c >= '0' && c <= '9')
        return (int8_t)(c - '0');
    c |= 0x20;
    if (c >= 'a' && c <= 'f')
        return (int8_t)(c - 'a' + 10);
    return -1;
}

/* The 16 bytes of a line of exactly 32 hexadecimal digits; 0 for any other line. */
static uint8_t parse_block(uint8_t block[16])
{
    for (uint8_t i = 0; i < 32; i++) {
        int8_t v = hex_value(line[i]);

        if (v < 0)
            return 0;
        block[i / 2] = (uint8_t)(block[i / 2] << 4 | v);
    }
    return line[32] == '\0';
}

static void put_hex(const uint8_t *b, uint8_t n)
{
    static const char digits[] = "0123456789abcdef";

    for (uint8_t i = 0; i < n; i++) {
        uart_tx(digits[b[i] >> 4]);
        uart_tx(digits[b[i] & 0x0f]);
    }
}

int main(void)
{
    uint8_t block[16] = {0};

    board_init();
    aes128_expand_key((const uint8_t *)key, round_keys);
    uart_puts("aes\n");
    for (;;) {
        uart_puts("pt: ");
        read_line(line, sizeof(line));
        if (!parse_block(block)) {
            uart_puts("ERR\n");
            continue;
        }
        trigger_pulse();
        /* Keeps the compiler from moving the encryption before the trigger. */
        __asm__ __volatile__("" ::: "memory");
        aes128_encrypt(round_keys, block);
        put_hex(block, 16);
        uart_tx('\n');
    }
}
