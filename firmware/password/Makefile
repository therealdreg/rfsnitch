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

# Builds password_8mhz.hex (3.3 V boards) and password_16mhz.hex (5 V boards) with avr-gcc 8 or
# newer, every time; the shipped files come from avr-gcc 14.3.0 and AVR-LibC 2.2.1.
# make PASSWORD=abc12 builds them with another password: a-z and 0-9, 2 to 16 characters.

MCU = atmega328p
PASSWORD = dr3gcl4
CFLAGS = -mmcu=$(MCU) -O2 -Wall -Wextra -std=gnu11 -DPASSWORD=$(PASSWORD)

# The C preprocessor spells PASSWORD into the firmware, so only these characters are safe in it.
# left takes each of them out of PASSWORD in turn: what is left must be nothing.
SAFE = a b c d e f g h i j k l m n o p q r s t u v w x y z 0 1 2 3 4 5 6 7 8 9
left = $(if $(2),$(call left,$(subst $(firstword $(2)),,$(1)),$(wordlist 2,99,$(2))),$(1))
ifneq ($(call left,$(PASSWORD),$(SAFE)),)
$(error PASSWORD: 2 to 16 characters from a-z and 0-9)
endif

all:
	avr-gcc $(CFLAGS) -DF_CPU=8000000UL -o password_8mhz.elf password.c
	avr-objcopy -O ihex -R .eeprom password_8mhz.elf password_8mhz.hex
	avr-gcc $(CFLAGS) -DF_CPU=16000000UL -o password_16mhz.elf password.c
	avr-objcopy -O ihex -R .eeprom password_16mhz.elf password_16mhz.hex

.PHONY: all
