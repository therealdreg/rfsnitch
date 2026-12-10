# rfsnitch

rfsnitch shows how to read a secret from the power a microcontroller uses. A small resistor in
the chip's supply turns its current into a voltage, a small transformer passes the fast part of
that voltage to an amplifier, and an oscilloscope records it. Everything here is for learning,
one step at a time, with real measurements.

Some of the ideas come from NewAE's ChipWhisperer project: our target board is their CW304
Notduino [1], and their password bypass lab [2] attacks a password check like ours. The code and
the firmware source here are our own, under the MIT license; the .hex files also hold AVR-LibC's
start-up code, under its own license.

## SPA: a password from the power trace

SPA means Simple Power Analysis. Paul Kocher, Joshua Jaffe and Benjamin Jun described it in their
1999 paper [3]: we look straight at the power a chip uses while it works. When the path the code
takes depends on a secret, the power trace can show that path, and so the secret.

In this lesson a chip checks a password, and we find the password one character at a time,
without knowing it.

### The bench

<p align="center">
  <img src="docs/img/bench_overview.jpg" width="720" alt="The whole bench seen from above">
</p>
<p align="center">
  <img src="docs/img/bench_closeup.jpg" height="400" alt="The target board and the Bus Pirate 6">
  <img src="docs/img/bench_lna.jpg" height="400" alt="The amplifier on the transformer">
</p>

- The oscilloscope, a Siglent SDS1202X-E [4]. Two signal cables go into its front: the
   amplifier's output into channel 1, through the small black block (a 50 Ω terminator), and the
   trigger probe into EXT. A USB cable at the back goes to the PC, which sets up the oscilloscope
   and reads every capture. Its screen shows the trigger menu: it starts a capture when the
   signal at EXT rises (Source EXT, Slope Rising).
- The purple board is the target, a Notduino [1]. Its long black chip is an ATmega328P [5], with
   an 8 MHz crystal next to it. It runs at 3.3 V and holds the password.
- The transformer, with the shunt, a 10 Ω resistor, soldered to it. The red clip takes the
   board's VCC to one end of the shunt, and the other end feeds the chip's VCC pin, so the current
   into that pin goes through the shunt. On this bench the transformer is connected the other way
   round, so all our traces come out upside down.
- The small green board is the amplifier, an LNA (low noise amplifier). It sits on the
   transformer's SMA connector and makes its tiny signal bigger: it is printed 32 dB, about 40
   times in voltage. A USB-C cable powers it, and a thin cable takes its output to channel 1.
- The black probe is the trigger. It goes from the chip's pin PC0 to the oscilloscope's EXT
   input.
- The colored wires go to a USB-serial adapter. The PC talks to the chip through it, and it
   also powers the board at 3.3 V.
- The box with the screen is a Bus Pirate 6 [6]. It switches the red LED on and off to add
   noise (see "Noise, and why we average").

### A power trace

A microcontroller works in tiny steps, one at each tick of its clock. Our chip ticks 8 million
times a second (8 MHz). At every tick it takes a short burst of current from its supply, and the
size and shape of the burst depend on what the chip is doing.

The current goes through the shunt and makes a small voltage across it. The transformer passes
the fast changes of that voltage to the amplifier, and the oscilloscope records what comes out.
That recording is a power trace.

![One capture of the attempt "0"](docs/img/spa_1_one_capture.png)

This is one capture while the chip checks a wrong password, "0". The bursts follow the chip's
clock: the black bar is 125 ns, one tick at 8 MHz. Our traces are upside down, so each burst
shows as a dip. That changes nothing in this lesson: we only compare traces with each other.

### The trigger

The oscilloscope has to know when to record. Our firmware raises its pin PC0 for 2.25 µs (18 ticks
at 8 MHz) just before it checks the password, the yellow band above. The probe takes that pin to the
oscilloscope's EXT input, and the oscilloscope starts each capture on the rising edge. So time 0 is
the same point of the program in every capture, and we can compare captures sample by sample. The
oscilloscope also keeps the 4 µs before the edge.

The pulse always has the same length, whatever you type, so it tells nothing by itself.

### Noise, and why we average

A real bench is noisy. To show what noise does, we add some on purpose: a red LED that blinks
100,000 times a second on the board's supply. Its long leg (the anode) goes to the board's VCC,
before the shunt, and its short leg to pin IO7 of a Bus Pirate 6. When IO7 is low the LED is on,
when IO7 is high it is off. The Bus Pirate's GND goes to the board's GND. The Bus Pirate 6 has a
120 Ω series resistor on each IO pin [6], which limits the LED's current; with another tool, put
about 120 Ω in series with the LED. In the Bus Pirate's terminal (firmware main branch @
e348f3c):

```console
HiZ> m dio


Mode: DIO

DIO> W 3.3

3.30V requested, closest value: 3.30V
300.0mA requested, closest value: 300.0mA
Undervoltage limit: 2.96V (10%)

Power supply:  Enabled
Vreg output: 3.2V, Vref/Vout pin: 3.2V, Current: 6.5mA

DIO> G 7


Period or frequency (ns, us, ms, Hz, kHz or Mhz) > 100kHz

Frequency: 100.000kHz = 100000Hz (100.00kHz)
Period: 10000ns (10.00us)

Actual frequency: 100000Hz (100.00kHz)
Actual period: 10000ns (10.00us)

Duty cycle (%) > 50%

Duty cycle: 50.00% = 5000ns (5.00us)
Actual duty cycle: 5003ns (5.00us)
Divider: 16, Period: 1499, Duty: 750

Generate frequency: Enabled on IO7
```

`W 3.3` turns on the Bus Pirate's power supply at 3.3 V on its VOUT pin. Its IO pins need a
voltage there to work [6]. Leave VOUT unconnected. `G 7` makes IO7 switch at 100 kHz, high
half of the time and low the other half. `g` stops it.

![Noise: the LED on the same supply](docs/img/spa_2_noise.png)

The top trace is the noisiest of 64 captures with the LED blinking. The middle one is the
average of the 64. The bottom one is the top minus the middle: what is left is the noise. Every
5 µs the noise steps up or down by about 45 mV at the oscilloscope: that is the LED switching.
The LED and the chip share the board's supply, so the trace moves each time the LED switches.

The LED does not know when the chip works, so its steps fall at a different place in each
capture, while the chip's pattern stays at the same place. When we average many captures, the
chip's pattern stays and the LED's steps cancel out. We measure the noise as rms, a kind of
average size of the wiggles: each capture with the LED was 32 mV to 37 mV rms away from the
average, 13 mV to 24 mV with the LED off, and the average of the 64 kept about 4 mV: averaging
64 captures divides random noise by √64 = 8.

### The filter

The LED's steps are slow: one every 5 µs. The chip's bursts are fast: one every 125 ns, and
faster inside each burst. So a filter can take away the slow part and keep the fast part.
spa.py takes away almost everything slower than 0.5 MHz:

![The filter on the same capture](docs/img/spa_3_filter.png)

The steps are gone. The short spikes at each switch are fast, so the filter keeps them. After
the filter, each capture with the LED was 20 mV to 27 mV rms away from the average, instead of
32 mV to 37 mV.

### Lining up the captures

The chip and the oscilloscope each run on their own clock, so the chip's ticks fall at a
slightly different place among the oscilloscope's samples, 2 ns apart, in every capture. In 64
captures of the same attempt, the shifts spread over 2.3 ns, with a standard deviation of
0.6 ns. A standard deviation tells how much numbers spread around their average.

![The same edge in 16 captures](docs/img/spa_4_align.png)

On the left, the same edge in 16 captures, as they came: they do not fall on top of each other.
spa.py lines up every capture with the first one. It uses the 2 µs right after the trigger,
where the chip runs the same instructions in every attempt, finds how far the capture is
shifted, and slides it back, by a fraction of a sample when needed. On the right, the same 16
captures after that. Lined up, the median capture was 11.9 mV rms away from the average instead
of 15.2 mV.

A ChipWhisperer can take its samples in step with the target's clock. NewAE calls this capture
synchronous to the target's clock, and says it helps attacks succeed at much lower sampling
frequencies than a conventional oscilloscope [7]. With an ordinary oscilloscope, we line the
captures up in software instead.

From here on, every figure shows the captures the way spa.py uses them: lined up, averaged and
filtered.

### The password check

This is the part of the firmware that checks the password
([firmware/password/password.c](firmware/password/password.c)):

```c
static uint8_t password_ok(void)
{
    uint8_t n = 0;

    /* A loop for any password length, so that each right character takes the same time. */
#pragma GCC unroll 1
    while (n < sizeof(password) && attempt[n] == password[n])
        n++;
    return n == sizeof(password);
}
```

It counts the characters that match, from the first one, and stops at the first one that does
not. If the first character is wrong, it stops at once. If it is right, the loop goes round once
more to look at the second one. Each round takes 10 ticks: two loads of 2 ticks each, a compare
that skips one instruction (2 ticks), an add (`subi r24, 0xFF`) and a compare (1 tick each), and
the jump back (2 ticks). The tick counts come from the datasheet's instruction set summary [5],
and the instructions from the firmware itself: `avr-objdump -D -m avr5 password_8mhz.hex` lists
them. At 8 MHz, 10 ticks are 1.25 µs.

All the times in this lesson are for the 8 MHz build in this repository, made with avr-gcc
14.3.0. The 16 MHz build has a 34-tick pulse (2.125 µs), its attempts part at 2.75 µs, and each
right character adds 0.625 µs.

The password is `dr3gcl4`. The attack does not know it.

### A wrong and a right first character

![A wrong and the right first character](docs/img/spa_5_two_attempts.png)

Two attempts: "a" (wrong) and "d" (right). Until about 3.4 µs the two lines almost match: the
chip runs the same instructions. The small differences there come from the data: the character
it loads, and what the attempt before left in a register (see "Each right character shows up
later"). At 3.375 µs, 27 ticks after the trigger, the chip compares the first character with
the password's. From the next tick, 3.5 µs, it runs different instructions: with "d" it goes
round the loop again, and the lines move apart.

### Try every candidate

The password is made of `a` to `z` and `0` to `9`: 36 possible characters. For the first
position we try all 36, and also a reference: an attempt that can never be right, "~". Then we
subtract the reference from each candidate:

![Each candidate minus the reference](docs/img/spa_6_subtract.png)

The 35 wrong candidates stop where the reference stops, so their difference stays near zero,
with small bumps from the data. The right one, "d", does not.

### A score for each candidate

To let the computer choose, we give each candidate a score: the size of its difference from the
reference, added up over 8 µs. The difference of "d" lasts about 6 µs, from 3.5 µs to about 9 µs
in the figure above; after that, the right and the wrong candidates give the same trace again,
and more samples would add only noise. For the first character, spa.py adds up the 8 µs after
the trigger:

![The score of each candidate, first character](docs/img/spa_7_scores_first.png)

"d" scores 10.3 times the average wrong candidate. spa.py accepts the winner only when it stands
more than 5 standard deviations above the others (the dashed line), so that a lucky wrong candidate
does not win. If no candidate does, it averages twice as many captures and tries again, up to 256.

### The next character

Now we know the first character. For the second one the reference is "d~" and the candidates
are "da" to "d9". The first character is right in all of them, so until the second check they
all run the same instructions. spa.py adds up the score over the 8 µs from the point where the
last right character showed up:

![The score of each candidate, second character](docs/img/spa_8_scores_second.png)

"dr" wins, at 11.3 times the average wrong one. We go on like this, one position at a time.

### Each right character shows up later

![Each right character](docs/img/spa_9_each_character.png)

Each line is a right prefix minus its reference: "d" minus "~", "dr" minus "d~", and so on. Each
line is the one above moved 1.250 µs later: one more round of the loop, 10 ticks. The black
marks come from the code: 3.5 µs for the first character, plus 1.25 µs for each right character
before. The bumps near 3 µs, the same in every line, come from the attempt before: a register still
holds the byte where the last check stopped, the end of the text after a right prefix and "~"
after its reference, until the loop loads the first character over it. We sent each attempt 16
times in a row, so the attempt before was the same one. When the
whole password is right, the chip answers `OK`, and the attack stops.

### The answer leaks too

The chip also hands its answer to its serial port 10 ticks later for each right character, so
the time of the answer can leak the password too. Kocher described timing attacks in 1996 [8].
This lesson looks only at the power.

### Run it yourself

You need:

- An ATmega328P board with a 10 Ω shunt in the chip's supply, like the Notduino above. NewAE's
  CW304 kit [1] comes with a 51 Ω shunt and no crystal: fit a 10 Ω resistor at R1, an 8 MHz
  crystal at Q1 with two 22 pF capacitors at C8 and C9, and put no jumper on JP2, JP8 or JP9.
- The 8 MHz build of the firmware is for a chip at 3.3 V with an 8 MHz crystal. The 16 MHz build
  is for a 5 V board at 16 MHz, such as an Arduino UNO with a shunt added; it has run only in a
  simulator so far.
- The transformer across the shunt, and the amplifier.
- An oscilloscope with an EXT trigger input. spa.py drives the Siglent SDS1202X-E, over USB or
  the LAN. For another oscilloscope, [rfsnitch/scopes/template.py](rfsnitch/scopes/template.py)
  says what a driver needs.
- A USB-serial adapter at the chip's voltage, with a DTR pin.
- Python 3.11 to 3.15. We use 3.14.

We run it on Windows 11. The code is written for Linux and macOS too, but we have not run it on
them yet.

#### Get the code

```
git clone https://github.com/therealdreg/rfsnitch
cd rfsnitch
```

#### Wire it

- PC0 (A0 on an Arduino) to the oscilloscope's EXT input, and the probe's ground clip to GND.
- The amplifier's output to channel 1, through a 50 Ω terminator.
- The USB-serial adapter: its TX to the chip's RX, its RX to the chip's TX, GND to GND, and its
  DTR to the chip's RESET through a 100 nF capacitor. spa.py and avrdude reset the chip through
  DTR. Arduino boards have that capacitor; the Notduino's serial header does not.
- If the adapter powers the board, as on our bench, its 3.3 V to the board's 3.3 V input.

#### Load the firmware

The two builds are ready in [firmware/password/](firmware/password/), with the password `dr3gcl4`:
`password_8mhz.hex` and `password_16mhz.hex`. They also hold AVR-LibC's start-up and watchdog code,
under its own license ([firmware/AVR-LibC-LICENSE.txt](firmware/AVR-LibC-LICENSE.txt)). If the chip
has the Arduino bootloader, avrdude [9] loads them through the USB-serial adapter, which resets the
chip through DTR. In `firmware/password/`:

```
avrdude -c arduino -P COM5 -b 57600 -p m328p -D -U flash:w:password_8mhz.hex:i
```

On an Arduino UNO, load `password_16mhz.hex` at 115200 instead.

Without a bootloader, use an ISP programmer such as a USBasp. **This command also writes the
chip's fuses**: lfuse 0xFF runs the chip from its crystal, so write it only with the crystal in
place.

```
avrdude -c usbasp -p m328p -B 125 -U efuse:w:0xFD:m -U hfuse:w:0xD9:m -U flash:w:password_8mhz.hex:i -U lfuse:w:0xFF:m
```

If avrdude says it cannot set the SCK period, the USBasp has an older firmware: close its slow
clock jumper for a new chip.

To build them yourself you need avr-gcc 8 or newer and AVR-LibC [10]. In `firmware/password/`,
`make` writes both .hex files again, and `make PASSWORD=abc12` builds them with another password,
of 2 to 16 characters from `a` to `z` and `0` to `9`. Without make, run these four lines there,
with your password in place of `dr3gcl4`:

```
avr-gcc -mmcu=atmega328p -O2 -Wall -Wextra -std=gnu11 -DPASSWORD=dr3gcl4 -DF_CPU=8000000UL -o password_8mhz.elf password.c
avr-objcopy -O ihex -R .eeprom password_8mhz.elf password_8mhz.hex
avr-gcc -mmcu=atmega328p -O2 -Wall -Wextra -std=gnu11 -DPASSWORD=dr3gcl4 -DF_CPU=16000000UL -o password_16mhz.elf password.c
avr-objcopy -O ihex -R .eeprom password_16mhz.elf password_16mhz.hex
```

The chip talks at 38400 baud, 8N1. It prints `password` once, then `pw: `. Type a password and
press Enter (nothing shows while you type), and it answers `OK` or `FAIL`.

#### Install the Python packages

In the `rfsnitch` folder:

```
python -m venv venv
venv\Scripts\python -m pip install -r requirements.txt
```

On Linux and macOS, `python3 -m venv venv` and then `venv/bin/python -m pip install -r
requirements.txt` (Ubuntu needs `sudo apt install python3-venv` first). From here on, `python`
means the Python in that venv: `venv\Scripts\python` on Windows, `venv/bin/python` on Linux and
macOS.

#### Let Python reach the oscilloscope

- Over USB on Windows, the oscilloscope needs the WinUSB driver. Zadig [11] installs it; if the
  oscilloscope is not in its list, choose Options, List All Devices. WinUSB takes the place of the
  driver that NI-VISA uses; Device Manager switches back.
- Over USB on Linux, a udev rule lets a normal user open it, and the dialout group the serial
  port; spa.py prints both when it needs them.
- Over the LAN, give its address: `--scope 192.168.1.50`, or put it in the `RFSNITCH_SCOPE_LAN`
  environment variable.

`python findscope.py` says which oscilloscope it found and how.

#### Run the attack

```
python spa.py --port COM5
```

On Linux the port looks like `/dev/ttyUSB0`, on macOS like `/dev/cu.usbserial-XXXX`. This is a
real run on the bench above, with the LED off:

```
scope: Siglent Technologies SDS1202X-E over USB (USB0::62701::60986::<serial number>::0::INSTR)
auto offset, probe at +0 V: -0.832 to +0.408 V (-0.712 to +0.368 V at 0.05 and 99.95 %), the larger peaks negative, 2.6 times the others
auto offset: +0.16 V, the window -1.160 to +0.832 V
position 0: 'd' at 21.0 sigma, M = 1, 5 s
position 1: 'r' at 22.0 sigma, M = 1, 5 s
position 2: '3' at 21.9 sigma, M = 1, 5 s
position 3: 'g' at 27.0 sigma, M = 1, 5 s
position 4: 'c' at 24.6 sigma, M = 1, 5 s
position 5: 'l' at 23.4 sigma, M = 1, 5 s
position 6: '4' at 33.7 sigma, M = 1, 5 s
password: dr3gcl4
259 captures in 37 s
alignment: the captures moved up to 1.84 ns, with a standard deviation of 0.61 ns
```

M is the number of captures averaged for each attempt, and sigma counts the standard deviations
by which the winner stands above the others. With the LED blinking at 100 kHz, the winners stood
5.6 to 8.3 sigma above the others, against 21.0 to 33.7 with the LED off. That was still enough
at M = 1, and the password came out in 37 s; in an earlier run with the LED, the first position
needed M = 2.

spa.py does all the steps above:

1. It finds the oscilloscope, resets the chip and waits for its `password` line.
2. It sets up the oscilloscope: channel 1 at 0.2 V per division, 20 MHz bandwidth limit,
   14,000 samples at 500 MSa/s from 4 µs before the trigger to 24 µs after it, and the trigger
   on EXT, rising, at 0.15 V. It centers the offset on a few captures of the target.
3. For each position it captures the reference and the 36 candidates, M times each (M is 1 to
   start with). It lines up each capture, averages the M captures of each attempt, filters the
   average and gives each candidate its score over 8 µs.
4. It keeps the winner when it stands more than 5 standard deviations above the others; if not,
   it doubles M and tries the position again.
5. It stops when the chip answers `OK`.

`--averages M` starts with more captures per attempt, `--raw` leaves out the alignment and the
filter, and `--save FILE` keeps the averaged traces of each position in a NumPy file.
`python spa.py --help` lists the others.

## References

1. NewAE Technology, "CW304 Notduino Target", ChipWhisperer documentation.
   https://chipwhisperer.readthedocs.io/en/latest/Targets/CW304%20Notduino%20Target.html
2. NewAE Technology, "SCA101 Part 2, Topic 1, Lab B: Power Analysis for Password Bypass",
   chipwhisperer-jupyter.
   https://github.com/newaetech/chipwhisperer-jupyter/blob/main/courses/sca101/Lab%202_1B%20-%20Power%20Analysis%20for%20Password%20Bypass%20(MAIN).ipynb
3. P. Kocher, J. Jaffe, B. Jun, "Differential Power Analysis", Advances in Cryptology, CRYPTO '99,
   LNCS 1666, Springer, 1999, pp. 388-397. https://doi.org/10.1007/3-540-48405-1_25
4. Siglent, SDS1000X-E series digital oscilloscopes.
   https://www.siglent.com/int/products-overview/sds1000x-e/
5. Microchip, "ATmega48A/PA/88A/PA/168A/PA/328/P Data Sheet", DS40002061B, 2020: the instruction
   set summary. https://www.microchip.com/en-us/product/ATmega328P
6. Bus Pirate, "Hardware Design, 6 REV 2" and the command reference.
   https://docs.buspirate.com/docs/hardware/bp6rev2/hardware/ and
   https://docs.buspirate.com/docs/command-reference/
7. NewAE Technology, "Capture" overview, ChipWhisperer documentation.
   https://chipwhisperer.readthedocs.io/en/latest/Capture/overview.html
8. P. C. Kocher, "Timing Attacks on Implementations of Diffie-Hellman, RSA, DSS, and Other
   Systems", Advances in Cryptology, CRYPTO '96, LNCS 1109, Springer, 1996, pp. 104-113.
   https://doi.org/10.1007/3-540-68697-5_9
9. AVRDUDE. https://github.com/avrdudes/avrdude
10. GCC (avr-gcc) and AVR-LibC. https://gcc.gnu.org/ and https://github.com/avrdudes/avr-libc
11. Zadig. https://zadig.akeo.ie/

To read more:

- P. Kocher, J. Jaffe, B. Jun, P. Rohatgi, "Introduction to differential power analysis",
  Journal of Cryptographic Engineering 1(1), 2011, pp. 5-27, open access.
  https://doi.org/10.1007/s13389-011-0006-y
- S. Mangard, E. Oswald, T. Popp, "Power Analysis Attacks: Revealing the Secrets of Smart
  Cards", Springer, 2007, chapter 5. https://doi.org/10.1007/978-0-387-38162-6

spa.py is built on NumPy, PyVISA and PyVISA-py, PyUSB, libusb, libusb-package and pySerial.
