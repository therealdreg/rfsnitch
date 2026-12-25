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

/* The target of the SPA lesson: a password check that stops at the first wrong character.
   Over the UART at 38400 8N1 it prints "password" once and then "pw: ". It reads a line
   (read_line() in board.h, the first 31 characters kept), answers "OK" or "FAIL" and prints
   "pw: " again. */

/* Before the headers, so that no macro of theirs can change the password's spelling. */
#ifndef PASSWORD
#define PASSWORD dr3gcl4
#endif
#define STR_(x) #x
#define STR(x) STR_(x)

static const char password[] = STR(PASSWORD);
/* spa.py's capture ends 24 us after the trigger: at 8 MHz that reaches the 16th character with
   avr-gcc 14.3.0, and the 12th with avr-gcc 15 or 16, whose loop is slower.
   With one character there would be no loop to time. */
_Static_assert(sizeof(password) >= 3 && sizeof(password) <= 17, "PASSWORD: 2 to 16 characters");

/* The unroll pragma below is new in avr-gcc 8. On this loop, versions 8 to 13 ignore it, with a
   warning: for a password of 2 or 3 characters they write no loop, and the timing changes. */
#if __GNUC__ < 8
#error "Build with avr-gcc 8 or newer"
#endif

#include "../common/board.h"

static char attempt[32];

/* Counts the characters that match, from the first one, and stops at the first that does not.
   The more characters are right, the longer it runs: that is what the power trace shows. */
static uint8_t password_ok(void)
{
    uint8_t n = 0;

    /* A loop for any password length, so that each right character takes the same time. */
#pragma GCC unroll 1
    while (n < sizeof(password) && attempt[n] == password[n])
        n++;
    return n == sizeof(password);
}

int main(void)
{
    board_init();
    uart_puts("password\n");
    for (;;) {
        uart_puts("pw: ");
        read_line(attempt, sizeof(attempt));
        trigger_pulse();
        /* Keeps the compiler from moving the check before the trigger. */
        __asm__ __volatile__("" ::: "memory");
        uart_puts(password_ok() ? "OK\n" : "FAIL\n");
    }
}
