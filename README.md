# rfsnitch

rfsnitch shows how to read a secret from the power a microcontroller uses. A small resistor in
the chip's supply turns its current into a voltage, a small transformer passes the fast part of
that voltage to an amplifier, and an oscilloscope records it. Everything here is for learning,
one step at a time, with real measurements.

Some of the ideas come from NewAE's ChipWhisperer project: our target board is their CW304 Notduino
[1], their password bypass lab [2] attacks a password check like ours, and their CPA lab [12]
attacks AES firmware as our CPA lesson does. The code and the firmware source here are our own,
under the MIT license; the .hex files also hold AVR-LibC's start-up and watchdog code, under its own
license.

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

### Run the SPA yourself

You need:

- An ATmega328P board with a 10 Ω shunt in the chip's supply, like the Notduino above. NewAE's
  CW304 kit [1] comes with a 51 Ω shunt and no crystal: fit a 10 Ω resistor at R1, an 8 MHz
  crystal at Q1 with two 22 pF capacitors at C8 and C9, and put no jumper on JP2, JP8 or JP9.
- The 8 MHz build of the firmware is for a chip at 3.3 V with an 8 MHz crystal. The 16 MHz build
  is for a 5 V board at 16 MHz, such as an Arduino UNO with a shunt added; it has run only in a
  simulator so far.
- The transformer across the shunt, and the amplifier.
- An oscilloscope with an EXT trigger input. spa.py and cpa.py drive the Siglent SDS1202X-E, over
  USB or the LAN. For another oscilloscope,
  [rfsnitch/scopes/template.py](rfsnitch/scopes/template.py) says what a driver needs.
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

On Linux and macOS, `python3 -m venv venv` and then
`venv/bin/python -m pip install -r requirements.txt` (Ubuntu needs `sudo apt install python3-venv`
first). From here on, `python` means the Python in that venv: `venv\Scripts\python` on Windows,
`venv/bin/python` on Linux and macOS.

#### Let Python reach the oscilloscope

- Over USB on Windows, the oscilloscope needs the WinUSB driver. Zadig [11] installs it; if the
  oscilloscope is not in its list, choose Options, List All Devices. WinUSB takes the place of the
  driver that NI-VISA uses; Device Manager switches back.
- Over USB on Linux, a udev rule lets a normal user open it, and the dialout group the serial
  port; spa.py and cpa.py print both when they need them.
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

## CPA: an AES key from many power traces

CPA means Correlation Power Analysis. Eric Brier, Christophe Clavier and Francis Olivier described
it in 2004 [13], and compared it with the Differential Power Analysis of Kocher, Jaffe and Jun [3].
In the SPA lesson the path of the code gave the password away. Our AES code encrypts with the same
instructions whatever the key and the plaintext are, so its path gives nothing away. What the key
changes is the data the chip moves, and the data changes the chip's current a little: too little to
read in one capture. So we capture the chip encrypting many random messages, and let statistics find
the key.

In this lesson the chip encrypts with AES-128 and a key that the attack does not know, and we find
all 16 bytes of the key, one byte at a time.

### AES in a few lines

AES-128 [14] turns a 16-byte message, the plaintext, into a 16-byte ciphertext, with a 16-byte key.
It works on the 16 bytes in 10 rounds. Before round 1, AddRoundKey XORs each byte of the plaintext
with the byte of the key in the same place. XOR (exclusive or) compares two bytes bit by bit: a bit
of the result is 1 where the two bits differ. Round 1 starts with SubBytes, which replaces each byte
with its entry in a fixed table of 256 bytes, the S-box. Then ShiftRows moves 12 of the 16 bytes to
other places, MixColumns mixes them in groups of four, and AddRoundKey XORs in the next round key,
16 bytes that AES makes from the key for each round. The other rounds repeat these steps, and the
last one leaves out MixColumns.

So after SubBytes, byte 0 of the chip's data is:

```
Sbox(plaintext[0] XOR key[0])
```

That value depends on one byte of the plaintext, which we choose, and one byte of the key. One byte
has only 256 possible values, so we can try them all, one key byte at a time. The whole key has
2^128 possible values, a number with 39 digits: far too many to try.

### The firmware

[firmware/aes/](firmware/aes/) has our own AES-128 in C, [aes128.c](firmware/aes/aes128.c), written
to be read, and the program around it, [aes.c](firmware/aes/aes.c). It prints `aes` once, then
`pt: `. Send it a line of 32 hexadecimal digits, the 16 bytes of a plaintext, and it answers with
the ciphertext, also in 32 hexadecimal digits; it skips an empty line, and answers `ERR` to any
other line. Just before it encrypts, it raises PC0 for 2.25 µs, the trigger, as the password
firmware does. All the times in this lesson are for the 8 MHz build.

Its S-box is the standard's table, its steps follow sections 5.1 and 5.2 of the standard [14], and
it computes MixColumns the way the AES proposal shows for 8-bit processors [15]. We checked it
against NIST's 284 known answer tests for AES-128 [16], the example in Appendix B of the standard,
and 100,000 random keys and plaintexts against another AES library, PyCryptodome [17]: every answer
was right. We also ran the .hex files in a cycle simulator, a program that executes the chip's
instructions and counts every tick: 200 random plaintexts each, every ciphertext right, and every
encryption of the 8 MHz build took the same 5,648 ticks from the trigger to the first byte of the
answer.

The key built into the firmware is `dr3gcl4-40c3-key`: 16 characters, so 16 bytes. The attack does
not know it.

### One capture of the encryption

![One capture of the encryption](docs/img/cpa_1_one_capture.png)

The oscilloscope records 70 µs, from 5 µs before the trigger to 65 µs after it: 17,500 samples, one
every 4 ns. The whole encryption takes about 0.7 ms, but the attack only needs its start. The cycle
simulator tells when each step runs: AddRoundKey reads the 16 key bytes from 7.75 µs to 28.6 µs, and
SubBytes looks up the 16 bytes from 31 µs to 43.25 µs, one byte after another. The lower panel shows
the lookups of bytes 0 to 5.

One capture does not show which value the chip looked up. We need many captures, and a way to
compare them with our guesses.

### The power follows the data

In the simplest model, each 1 bit the chip moves takes a little more current than a 0, so the
current follows the number of 1 bits in a byte, its Hamming weight. 0x marks a byte written in
hexadecimal: the Hamming weight of 0x00 is 0, that of 0x0F is 4, and that of 0xFF is 8. Brier et al.
count the bits that change from an earlier value, the Hamming distance; counting the 1 bits is the
case where that earlier value is 0 [13].

![The power follows the data](docs/img/cpa_2_power_follows_data.png)

Here we cheat once, to show the idea. We know the key, so for each of 1,000 captures we work out
byte 0's S-box result and count its 1 bits. Each dot is one capture: its count of 1 bits, and the
value of its trace at 31.53 µs, about four ticks after the chip looks up byte 0. The red line joins
the average of each column: each 1 bit makes the dip about 20 mV deeper. Our traces are upside down,
so more current makes a deeper dip.

Around the average of their column, the dots spread with a standard deviation of 19.5 mV: the noise
is as big as the difference one bit makes. That is why one capture cannot tell you the bits. As in
the SPA lesson, noise that does not follow the data cancels out over many captures (see "Noise, and
why we average"), and what follows the data stays.

### Guess, predict, compare

The attack does not know the key, so it guesses. For a guess of key byte 0, say 0x00, it predicts
the 1 bits in each capture: the 1 bits of Sbox(plaintext[0] XOR 0x00). If the guess is right, the
predictions are the real counts, and the traces follow them as in the figure above. If it is wrong,
the predictions are other numbers, and the traces do not follow them.

The correlation coefficient, r, measures how well two lists of numbers go up and down together: 1
when their points lie on a rising straight line, -1 when they lie on a falling one, near 0 when the
two lists have nothing to do with each other. Brier et al. call it the correlation factor [13]; it
is better known as Pearson's correlation coefficient. The attack does not know when the chip handles
byte 0, so cpa.py takes the correlation of the predictions with the traces at every one of the
17,500 samples, for each of the 256 guesses.

![The correlation of each guess](docs/img/cpa_3_correlation.png)

The right guess, 0x64 (the letter "d"), reaches -0.82 at 31.53 µs. It is negative because our traces
are upside down: more current makes a deeper dip. Right after the dip the trace swings back up, and
there, at 31.60 µs, the right guess reaches +0.60. The sign changes from one moment to the next, so
cpa.py looks at the size of the correlation, |r|; that way it also works with the transformer either
way round. The right guess reaches -0.75 again at 50 µs, while MixColumns works on the column of
four bytes that holds byte 0.

The 255 wrong guesses (gray) stay within about 0.25 of zero. Part of that comes by chance: with
1,000 captures and 17,500 samples, a wrong guess finds a little correlation somewhere. Part comes
from other values the chip handles. Near 8 µs, where the chip XORs the plaintext byte with the key
byte, the predictions of some wrong guesses resemble that XOR a little. Near 31 µs and 50 µs, where
the right guess peaks, they resemble the right predictions a little (see "Why after the S-box").

### The right guess stands out

![The largest |r| of each guess](docs/img/cpa_4_guesses.png)

For each guess cpa.py keeps the largest |r| anywhere in the capture, and picks the guess with the
largest of all. For byte 0 that is 0x64, at 0.82; the best wrong guess, 0x90, reaches 0.25.

### Why after the S-box

The XOR before the S-box leaks even more: the 1 bits of plaintext[0] XOR key[0] reach |r| = 0.965 at
8.53 µs. But for that value the guess with every bit flipped, 0x9b, predicts exactly 8 minus the
right count, so its |r| is exactly the same, 0.965, and the attack cannot tell the two apart. Other
guesses come close too: 0x30 reaches 0.937. The S-box scrambles its input: flip one bit of the input
and, on average, about 4 of the 8 bits of the output change. So the predictions of a wrong guess
hardly resemble the right ones: for any key, their correlation with the right ones is between -0.23
and +0.19.

### Every byte has its moment

cpa.py does the same for each of the 16 key bytes: plaintext byte 1 for key byte 1, and so on.

![Each byte leaks when the chip works on it](docs/img/cpa_5_each_byte.png)

Each row is the correlation of the right guess of one byte, stretched to its own peak, which is
written next to it: from 0.33 for byte 1 to 0.89 for byte 12. The marks come from the cycle
simulator: when the chip looks up the byte in the S-box, when it stores the result in memory, and
when MixColumns reads it again. Bytes 0, 4, 8 and 12 stay where they are in ShiftRows, so the chip
stores them right after the lookup. It keeps the others in its registers until it stores them in
their new places, from 43.5 µs to 46.25 µs. Six bytes peak within 0.3 µs after a mark. The others
peak later, up to 6.5 µs after their last mark: the simulator marks only the loads and stores, and
the chip also uses the values inside its registers. cpa.py takes whichever moment leaks most. That
is why the capture goes on to 65 µs: cut at 44 µs, right after the lookups, the same captures gave
no key, even all 1,000 of them, with six bytes still wrong.

Byte 1 leaks least: with all 1,000 captures, its right guess reaches 0.33, and the best wrong guess
0.26.

### How many captures

cpa.py runs the attack every 50 captures. It stops as soon as the key it found encrypts the first
plaintext to the ciphertext the chip answered: if that works, the key is right, and nobody had to
know it in advance.

![How many captures it takes](docs/img/cpa_6_how_many.png)

We captured three sets of 1,000, two with the LED off and one with it blinking at 100 kHz, and ran
cpa.py's attack on each set in 20 random orders. Most bytes come out quickly: with 100 captures,
about 15 of the 16 were right with the LED off. For the whole key, cpa.py needed a median of 250
captures with the LED off, from 100 to 550 depending on the order. The second set needed 300, from
150 to 850, and the set with the LED blinking 250, from 150 to 450. In both bench runs of "Run the
CPA yourself", byte 1 was the last to come out: at 200 captures with the LED off, and at 650 with
the LED blinking. A new run can need more than the random orders show, because they all reuse one
set of captures.

The LED's noise is mostly slow, and the filter takes most of it away (see "The filter" in the SPA
lesson): with the LED blinking, the median capture was 38.5 mV rms away from the average before the
filter and 27.6 mV after it, against 22.4 mV and 21.1 mV with the LED off. With `--raw`, which
leaves out both the alignment and the filter, the set with the LED blinking needed a median of 350
captures, from 200 to 950, and at 100 captures only about 9 bytes were right instead of 14. With the
LED off, the alignment and the filter helped less: a median of 250 and 300 against 300 and 300 with
`--raw`. At 250 MSa/s a sample is 4 ns, and to line up, the captures moved by up to 4.9 ns to 6.6 ns
in the three sets: more than a sample (see "Lining up the captures").

### Run the CPA yourself

Get the code, wire the board, install the Python packages and let Python reach the oscilloscope as
in "Run the SPA yourself". Then:

#### Load the firmware

The two builds are ready in [firmware/aes/](firmware/aes/), with the key `dr3gcl4-40c3-key`:
`aes_8mhz.hex` and `aes_16mhz.hex`. As with the password firmware, they also hold AVR-LibC's
start-up and watchdog code, under its own license. With the Arduino bootloader, in `firmware/aes/`:

```
avrdude -c arduino -P COM5 -b 57600 -p m328p -D -U flash:w:aes_8mhz.hex:i
```

On an Arduino UNO, load `aes_16mhz.hex` at 115200 instead. The 16 MHz build has run only in the
cycle simulator so far. Without a bootloader, use the USBasp command of "Run the SPA yourself", with
`aes_8mhz.hex` in place of `password_8mhz.hex`: it writes the fuses too.

To build them yourself, in `firmware/aes/`, `make` writes both .hex files again, and
`make KEY=abcdefghij012345` builds them with another key, of 16 characters from `a` to `z`, `0` to
`9` and `-`. Without make, run these four lines there, with your key in place of `dr3gcl4-40c3-key`:

```
avr-gcc -mmcu=atmega328p -O2 -Wall -Wextra -std=gnu11 -DKEY=dr3gcl4-40c3-key -DF_CPU=8000000UL -o aes_8mhz.elf aes.c aes128.c
avr-objcopy -O ihex -R .eeprom aes_8mhz.elf aes_8mhz.hex
avr-gcc -mmcu=atmega328p -O2 -Wall -Wextra -std=gnu11 -DKEY=dr3gcl4-40c3-key -DF_CPU=16000000UL -o aes_16mhz.elf aes.c aes128.c
avr-objcopy -O ihex -R .eeprom aes_16mhz.elf aes_16mhz.hex
```

The chip talks at 38400 baud, 8N1. It prints `aes` once, then `pt: `. Type 32 hexadecimal digits
and press Enter (nothing shows while you type), and it answers the ciphertext. With the key
above, 32 zeros give `b55522f3dd5d9d20324cd8b80f508af8`.

#### Run the attack

```
python cpa.py --port COM5
```

This is a real run on the bench above, with the LED off. cpa.py calls each capture a trace:

```
scope: Siglent Technologies SDS1202X-E over USB (USB0::62701::60986::<serial number>::0::INSTR)
auto offset, probe at +0 V: -0.952 to +0.464 V (-0.872 to +0.424 V at 0.05 and 99.95 %), the larger peaks negative, 3.1 times the others
auto offset: +0.2 V, the window -1.200 to +0.792 V
50 traces: 6481335763c98f2d343c63332d816579 does not check out, 8 s
100 traces: 642d3367636c342d343063332d6b6579 does not check out, 17 s
150 traces: 642d3367636c342d343063332d6b6579 does not check out, 25 s
200 traces: 64723367636c342d343063332d6b6579 checks out, 33 s
byte  guess  peak |r|  best wrong  at (us)
   0     64     0.824       0.400    31.53
   1     72     0.400       0.387    37.80
   2     33     0.603       0.375    64.66
   3     67     0.595       0.416    62.03
   4     63     0.750       0.397    55.89
   5     6c     0.660       0.383    49.90
   6     34     0.451       0.360    36.78
   7     2d     0.610       0.361    64.52
   8     34     0.780       0.381    38.04
   9     30     0.627       0.362    58.02
  10     63     0.813       0.402    51.54
  11     33     0.692       0.343    47.01
  12     2d     0.891       0.360    41.27
  13     6b     0.486       0.371    44.14
  14     65     0.808       0.357    59.66
  15     79     0.908       0.378    46.52
key: 64723367636c342d343063332d6b6579
key as text: dr3gcl4-40c3-key
found with 200 traces in 33 s
alignment: the captures moved up to 9.48 ns, with a standard deviation of 2.18 ns
```

Each line that starts with a number of traces is one attack: the key it found, and whether that key
encrypts the first plaintext to the ciphertext the chip sent. The table gives, for each byte of the
key, the guess, its largest |r|, the largest |r| of the 255 wrong guesses, and when the peak came.
With 200 traces, chance gives the wrong guesses more correlation than with 1,000: up to 0.34 to 0.42
here. The key bytes are the characters of `dr3gcl4-40c3-key`: 0x64 is "d", 0x72 is "r", and so on.
With the LED blinking at 100 kHz, the next run found the key with 650 traces, in 110 s.

cpa.py does all the steps above:

1. It finds the oscilloscope, resets the chip and waits for its `aes` line.
2. It sets up the oscilloscope: channel 1 at 0.2 V per division, 20 MHz bandwidth limit, 5 µs per
   division and 14,000 points, which the SDS1202X-E gives as 17,500 samples at 250 MSa/s, from 5 µs
   before the trigger to 65 µs after it. The trigger is on EXT, rising, at 0.15 V. It centers the
   offset on a few captures of the target.
3. It sends a new random plaintext for each capture, and keeps the trace with its plaintext and the
   chip's ciphertext. It lines up each capture with the first one and filters it.
4. Every 50 captures it runs the attack on all the captures so far, and stops as soon as the key
   checks out, or at 1,000 captures.

`--traces N` uses at most N traces, `--every N` runs the attack every N traces, `--raw` leaves out
the alignment and the filter, `--save FILE` keeps the traces in a NumPy file, and `--load FILE` runs
the attack again on such a file, with no oscilloscope or chip. `python cpa.py --help` lists the
others.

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
12. NewAE Technology, "SCA101 Part 4, Topic 2: CPA on Firmware Implementation of AES",
    chipwhisperer-jupyter.
    https://github.com/newaetech/chipwhisperer-jupyter/blob/main/courses/sca101/Lab%204_2%20-%20CPA%20on%20Firmware%20Implementation%20of%20AES%20(MAIN).ipynb
13. E. Brier, C. Clavier, F. Olivier, "Correlation Power Analysis with a Leakage Model",
    Cryptographic Hardware and Embedded Systems, CHES 2004, LNCS 3156, Springer, 2004,
    pp. 16-29. https://doi.org/10.1007/978-3-540-28632-5_2
14. National Institute of Standards and Technology, "Advanced Encryption Standard (AES)", FIPS
    197-upd1, 2001, updated May 9, 2023. https://doi.org/10.6028/NIST.FIPS.197-upd1 (a copy is
    in [stuff/](stuff/))
15. J. Daemen, V. Rijmen, "AES Proposal: Rijndael", document version 2, AES algorithm submission,
    September 1999, section 5.1.
    https://csrc.nist.gov/csrc/media/projects/cryptographic-standards-and-guidelines/documents/aes-development/rijndael-ammended.pdf
16. National Institute of Standards and Technology, Cryptographic Algorithm Validation Program:
    L. E. Bassham III, "The Advanced Encryption Standard Algorithm Validation Suite (AESAVS)",
    2002, and the AES Known Answer Test vectors, KAT_AES.zip.
    https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/block-ciphers
17. PyCryptodome. https://www.pycryptodome.org/

To read more:

- P. Kocher, J. Jaffe, B. Jun, P. Rohatgi, "Introduction to differential power analysis",
  Journal of Cryptographic Engineering 1(1), 2011, pp. 5-27, open access.
  https://doi.org/10.1007/s13389-011-0006-y (a copy is in [stuff/](stuff/))
- S. Mangard, E. Oswald, T. Popp, "Power Analysis Attacks: Revealing the Secrets of Smart
  Cards", Springer, 2007: chapter 5 for SPA, chapter 3 for the power models and chapter 6 for
  CPA. https://doi.org/10.1007/978-0-387-38162-6

spa.py and cpa.py are built on NumPy, PyVISA and PyVISA-py, PyUSB, libusb, libusb-package and
pySerial.
