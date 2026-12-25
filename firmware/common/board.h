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

/* What every target firmware shares: the ATmega328P at 8 MHz (3.3 V) or 16 MHz (5 V), the
   UART at 38400 8N1 and the trigger on PC0 (A0 on an Arduino UNO or Nano). */
#ifndef BOARD_H
#define BOARD_H

#include <avr/io.h>
#include <avr/wdt.h>
#include <util/delay.h>

#if F_CPU != 8000000UL && F_CPU != 16000000UL
#error "Build with F_CPU=8000000UL or F_CPU=16000000UL"
#endif

#define BAUD 38400UL
#define UBRR_VALUE ((F_CPU / (16UL * BAUD)) - 1UL)

#define TRIGGER_DDR DDRC
#define TRIGGER_PORT PORTC
#define TRIGGER_BIT PC0

/* A bootloader can leave the watchdog on, and it would reset the chip in the middle of an
   attack. After a watchdog reset, WDRF has to be cleared before the watchdog can be turned off. */
static void watchdog_off(void) __attribute__((naked, used, section(".init3")));
static void watchdog_off(void)
{
    MCUSR = 0;
    wdt_disable();
}

/* Sets every pin, whatever a bootloader left: the trigger an output, the unused IO pins inputs
   with pull-ups. The peripherals the firmware does not use are stopped. */
static inline void board_init(void)
{
    DDRB = 0;
    PORTB = 0x3F;
    DDRC = (1 << TRIGGER_BIT);
    PORTC = 0x3E;
    DDRD = 0;
    PORTD = 0xFF;
    ACSR = (1 << ACD);
    PRR = (1 << PRTWI) | (1 << PRTIM2) | (1 << PRTIM0) | (1 << PRTIM1) | (1 << PRSPI) |
          (1 << PRADC);
    UCSR0A = 0;
    UBRR0H = (uint8_t)(UBRR_VALUE >> 8);
    UBRR0L = (uint8_t)UBRR_VALUE;
    UCSR0B = (1 << RXEN0) | (1 << TXEN0);
}

static inline void uart_tx(char c)
{
    while (!(UCSR0A & (1 << UDRE0)))
        ;
    UDR0 = (uint8_t)c;
}

static inline char uart_rx(void)
{
    while (!(UCSR0A & (1 << RXC0)))
        ;
    return (char)UDR0;
}

static inline void uart_puts(const char *s)
{
    while (*s)
        uart_tx(*s++);
}

/* Reads a line into buf: it ends at \r or \n, empty lines are skipped, NUL bytes are dropped,
   the first size - 1 characters are kept and nothing is echoed. */
static inline void read_line(char *buf, uint8_t size)
{
    uint8_t n = 0;

    for (;;) {
        char c = uart_rx();

        if (c == '\r' || c == '\n') {
            if (n > 0)
                break;
        } else if (c != '\0' && n < size - 1) {
            buf[n++] = c;
        }
    }
    buf[n] = '\0';
}

/* The scope triggers on the rising edge and puts time 0 there. The pulse is the same width every
   time, so it tells nothing about the data. */
static inline void trigger_pulse(void)
{
    TRIGGER_PORT |= (1 << TRIGGER_BIT);
    _delay_us(2);
    TRIGGER_PORT &= ~(1 << TRIGGER_BIT);
}

#endif
