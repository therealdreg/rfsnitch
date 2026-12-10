# rfsnitch

rfsnitch shows how to read a secret from the power a microcontroller uses. A small resistor in
the chip's supply turns its current into a voltage, a small transformer passes the changes of
that voltage to an amplifier, and an oscilloscope records them. Everything here is for learning,
one step at a time, with real measurements.

Some of the ideas come from NewAE's ChipWhisperer project: our target board is their CW304 Notduino
[1], their password bypass lab [2] attacks a password check like ours, their CPA lab [12] attacks
AES firmware as our CPA lesson does, and we count the place of the right key guess as their
analyzer does [21]. The code and the firmware source here are our own, under the MIT license; the
.hex files also hold AVR-LibC's start-up and watchdog code, under its own license.

## Words you will meet

These come up all through the lessons:

- A microcontroller is a small computer in one chip. We attack an ATmega328P and call it the chip;
  the target is the chip on its board.
- Voltage is the electric push between two points, in volts (V): 1 mV is a thousandth of a volt.
  Current is how much electric charge flows each second, in amperes (A): 1 mA is a thousandth of an
  ampere. Power is voltage times current.
- A resistor holds back the current, and its size is in ohms (Ω): 1 MΩ is a million ohms.
- VCC is the plus side of a supply, 3.3 V on our board, and GND (ground) its minus side, 0 V.
- Firmware is the program that runs inside a chip.
- A pin is one of the chip's metal legs. It is high when the chip puts its supply's voltage on it,
  and low at 0 V.
- 1 µs is a millionth of a second, and 1 ns a thousandth of a µs. A frequency counts how many times
  a second something repeats: 1 kHz is a thousand times a second, and 1 MHz a million.
- An oscilloscope (scope for short) draws a voltage against time. It measures the voltage many
  times a second, and each measurement is a sample: 500 MSa/s means 500 million samples a second,
  one every 2 ns. Its screen has a grid, and each square is a division: at 0.2 V per division, a
  square is 0.2 V tall. Its inputs are channels, and ours uses channel 1. Its bandwidth limit is a
  filter that weakens what is faster than a set frequency, such as 20 MHz. One recording is a
  capture, and the line it draws is a trace: a power trace when it follows a chip's current.
- A bit is a 0 or a 1, and a byte is 8 bits. Hexadecimal writes numbers with 16 digits, 0 to 9 and a
  to f, each worth 4 bits, so two of them write one byte. 0x marks a number written that way: 0x64
  is 100 (6 × 16 + 4).

## How it works

### Side channels

A chip that checks a password replies OK or FAIL. One that encrypts scrambles a message with a
secret key, a number that sets the scrambling, and replies with the scrambled message, the
ciphertext: whoever has the key can unscramble every message. While a chip works, it also gives
away things nobody meant it to: how long it takes, how much current it draws, the radio waves it
sends out. Each of these is a side channel, and an attack that reads a secret through one is a
side-channel attack; the field is called side-channel analysis, SCA for short. Paul Kocher showed in
1996 that the time an operation takes can give a key away [8], and in 1999, with Joshua Jaffe and
Benjamin Jun, that the power a chip uses can too [3]: that is power analysis. Our chip's supply
stays near 3.3 V, so the power it uses rises and falls with its current, and we measure the
current. Simple Power Analysis (SPA) reads the secret from the shape of the power traces, as the
SPA lesson does. Differential Power Analysis (DPA) [3] and Correlation Power Analysis (CPA) [13]
find it with statistics over many captures, as the CPA lesson does.

### Why the current follows the work

A microcontroller works in tiny steps, one at each tick of its clock, and ours ticks 8 million
times a second (8 MHz). The ATmega328P is a CMOS chip [5]: it is built from transistors, tiny
switches that turn on and off. Each time one switches, a little electric charge moves, and the
current the chip takes from its supply changes with it [20]. At every tick many switches move at
once, so the current comes in a short burst at every tick. Different work moves different switches:
an addition, for example, may use other circuits than moving a value into a register, a tiny memory
inside the chip, so the two can draw different currents [20]. The data counts too, as "The power
follows the data" shows on our chip in the CPA lesson.

So the current gives away what the chip does and the data it works on. In the SPA lesson the
password check stops at the first wrong character, and the current shows when it stops: we try each
character in turn and keep the one that keeps the chip busy longer. In the CPA lesson the chip works
on bytes made from the key and the message, and the current follows how many of their bits are 1:
the attack guesses each byte of the key, predicts those bits for every capture, and keeps the guess
whose predictions rise and fall with the current.

### From the current to the screen

These parts turn the chip's current into a voltage and carry its changes to the oscilloscope,
joined as the sketch shows:

![How the parts are joined](docs/img/bench_sketch.png)

### The shunt turns the current into a voltage

An oscilloscope measures voltage, so the current has to become a voltage first. A resistor does
that: the voltage across it, between its two ends, is the current through it times its resistance,
V = I × R (Ohm's law). Our shunt is a 10 Ω resistor in the wire that feeds the chip's VCC pin, so
the current the chip takes through that pin goes through the shunt, and a steady extra milliampere
makes 10 mV more across it. The chip then gets a little less than 3.3 V, so the shunt must stay
small. The shunt is the part that senses the current: everything after it only carries the changes
of its voltage to the oscilloscope.

### The capacitor

A capacitor is two metal plates with an insulator between them, so no current can cross it. When
the voltage across it changes, charge piles up on one plate and leaves the other, and while that
happens a current flows in the wires on both sides. When the voltage stops changing, the current
stops. So a capacitor in series, one after the other with something else in the same wire, lets
changes through and blocks a current that stays steady, called DC (direct current). Its size is in
farads: 1 µF is a thousand nF, and 1 nF is a thousand pF. The capacitors we add do three jobs on
our bench:

- The 100 nF in series with the primary, the transformer's first coil ("The transformer" comes
  next), keeps steady current out of it. To a steady current the primary is only a coil of wire, a
  fraction of an ohm, so without the capacitor most of the chip's steady current would take that
  easy path around the 10 Ω shunt, through the coil.
- The 100 nF from the USB-serial adapter's DTR pin, which the PC can switch, to the chip's RESET
  pin, which restarts the chip, passes only DTR's change: when the PC turns DTR on, RESET gets a
  short pulse, and the chip restarts once.
- The two 22 pF next to the crystal, the part that sets the speed of the chip's clock, let it run:
  the chip's data sheet recommends two equal ones of 12 pF to 22 pF [5].

### The transformer

A transformer is two coils of wire around one core, a piece of magnetic material. A changing current
in the first coil, the primary, makes a changing magnetic field in the core, and that changing field
makes a voltage in the second coil, the secondary. A steady current makes a steady field, which
makes no voltage, so a transformer, like a capacitor, passes only changes. Ours, the Mini-Circuits
T1-1T-X65+, is 1:1: the secondary gives about the voltage the primary gets [18], so it does not make
the signal bigger. It is made for changes from 0.08 MHz to 200 MHz [18], and the chip's bursts,
8 million a second, fall inside that range. No wire inside the transformer joins its two coils: the
voltage gets across through the core. If you swap the two ends of either coil, the voltage on the
secondary turns upside down.

A capacitor alone, from one end of the shunt to the amplifier, also passes the changes, and on a
quiet bench it did about as well in our tests. But a supply is never perfectly steady. When it
moves slowly, both ends of the shunt move together, and a capacitor alone passes that movement on,
because the amplifier then sees one end of the shunt against GND. The primary sits across the
shunt, so the transformer gets only the difference between the two ends, and a slow movement of
the whole supply hardly reaches it. A fast one does. In our tests on our board, an LED switching
on the supply 100,000 times a second got through the transformer about 56 times less than through
a capacitor alone. At 3 MHz it got through the transformer a third to a half as much as through
the capacitor, and above about 9 MHz more.

### The amplifier and the 50 Ω load

The voltage across the shunt is small, so an amplifier makes it bigger before the oscilloscope
records it. Ours is an LNA, a low noise amplifier, made to add little noise of its own. Noise is the
random wiggle that every circuit adds. The amplifier's gain is how many times bigger it makes the
signal. The module is printed "Gain: 32dB" and "Vcc: 5V": decibels (dB) measure a ratio, and 32 dB
is about 40 times in voltage. On another Notduino of ours, we measured the part of the chip's signal
at the clock's frequency, 8 MHz, a smooth wave that rises and falls once each tick: 12 mV peak to
peak (from its lowest to its highest) at the chip's VCC pin, and 382 mV at the amplifier's output.
That is 32 times bigger, through the transformer and the amplifier together: a little less than the
40 times of the print, and the transformer takes a small part of that [18].

A coax cable made for 50 Ω, a wire inside a round shield, takes the amplifier's output to the
oscilloscope. Amplifiers made for radio, like this one, are made to feed a 50 Ω load, the
resistance at the far end of the cable: their gain is given for it, and the cable passes the signal
cleanly into 50 Ω only. Into any other load, part of the signal bounces back up the cable, nearly
all of it at 1 MΩ, and the oscilloscope's input is 1 MΩ. So a terminator, a 50 Ω resistor in a
small plug on channel 1, gives the amplifier the load it is made for.

### The oscilloscope and the trigger

While it waits for the signal at its trigger input, EXT, to rise, an oscilloscope samples all the
time; then it keeps only a stretch of time around that moment, some of it from before. "The trigger"
shows the pulse our firmware puts on pin PC0 for this, and a probe takes that pin to EXT. A chip in
a real product gives no such pulse; ours does, to keep the lessons simple. The PC sets the
oscilloscope up and reads each capture over USB or the LAN (a local network). It also talks to the
chip through the USB-serial adapter: spa.py sends password attempts, cpa.py sends messages to
encrypt, and both read the chip's answers. They are the programs of the two lessons.

## SPA: a password from the power trace

SPA looks straight at the power a chip uses while it works [3]. When the path the code takes
depends on a secret, the power trace can show that path, and so the secret.

In this lesson a chip checks a password, and we find the password one character at a time,
without knowing it.

The check stops at the first wrong character, so each right character keeps the chip busy a little
longer: 1.25 µs on our chip. The power trace shows when the check stops. To see that we need clean
captures, and the first sections show how we get them.

### The bench

<p align="center">
  <img src="docs/img/bench_overview.jpg" width="720" alt="The whole bench seen from above">
</p>
<p align="center">
  <img src="docs/img/bench_closeup.jpg" height="400" alt="The target board and the Bus Pirate 6">
  <img src="docs/img/bench_lna.jpg" height="400" alt="The amplifier on the transformer">
</p>

- The oscilloscope, a Siglent SDS1202X-E [4]. Two signal cables go into its front: the amplifier's
  output into channel 1, through the small black block (a 50 Ω terminator), and the trigger probe
  into EXT. A USB cable at the back goes to the PC, which sets up the oscilloscope and reads every
  capture. Its screen shows the trigger menu: it starts a capture when the signal at EXT rises
  (Source EXT, Slope Rising). spa.py and cpa.py set channel 1, the time scale and the trigger
  themselves, and turn channel 2 off.
- The purple board is the target, a Notduino [1]. Its long black chip is an ATmega328P [5], with an
  8 MHz crystal next to it, the part that sets the speed of the chip's clock. It runs at 3.3 V and
  holds the password.
- The shunt is a 10 Ω resistor, and the pickup is our name for the transformer with its 100 nF
  capacitor. On our board they plug in, so that they come out and go back. The red clip takes the
  board's VCC to one end of the shunt, and the other end feeds the chip's VCC pin, so the current
  into that pin goes through the shunt. On a Notduino built from NewAE's kit, the shunt is R1 and
  the pickup is soldered across it ("Run the SPA yourself" says how). On this bench the transformer
  is connected the other way round, so all our traces come out upside down. Either way works:
  spa.py compares traces with each other, and cpa.py's statistics ignore the sign.
- The small green board is the amplifier, the LNA. Its input sits on the transformer's SMA
  connector, a small round connector that screws on, and it makes the transformer's tiny signal
  bigger. A USB-C cable powers it, and the coax cable takes its output to channel 1.
- The black probe is the trigger. It goes from the chip's pin PC0 to the oscilloscope's EXT input,
  with its ground clip on GND.
- The colored wires go to a USB-serial adapter. The PC talks to the chip through it, and it also
  powers the board at 3.3 V.
- The box with the screen is a Bus Pirate 6 [6]. It blinks a red LED on the board's supply, to make
  the bench noisier on purpose. The two are optional (see "Noise, and why we average").

### A power trace

![One capture of the attempt "0"](docs/img/spa_1_one_capture.png)

This is one capture while the chip checks a wrong password, "0". It swings around 0 V because only
the changes of the shunt's voltage get through, made bigger by the amplifier. The bursts follow the
chip's clock: the black bar is 125 ns, one tick at 8 MHz. Our traces are upside down, so each burst
shows as a dip. That changes nothing in this lesson: we only compare traces with each other.

### The trigger

The oscilloscope has to know when to record. Our firmware raises its pin PC0 for 2.25 µs (18 ticks
at 8 MHz) just before it checks the password, the yellow band above. The probe takes that pin to the
oscilloscope's EXT input, and the oscilloscope starts each capture on the rising edge. So time 0 is
almost the same point of the program in every capture, and we can compare captures sample by
sample ("Lining up the captures" deals with the "almost"). The oscilloscope also keeps the 4 µs
before the edge.

The pulse always has the same length, whatever you type, so it tells nothing by itself.

### Noise, and why we average

A real bench is noisy. To show what noise does, we add some on purpose: a red LED that blinks
100,000 times a second on the board's supply. At that speed it looks lit all the time. Its long leg
(the anode) goes to the board's VCC before the shunt, on the end the red clip holds, and its short
leg to pin IO7 of a Bus Pirate 6. When IO7 is low the LED is on, when IO7 is high it is off. The Bus
Pirate's GND goes to the board's GND. The Bus Pirate 6 has a 120 Ω series resistor on each IO pin
[6], which limits the LED's current; with another tool, put about 120 Ω in series with the LED. The
LED and the Bus Pirate are optional: "Add the noise" in "Run the SPA yourself" sets them up.

![Noise: the LED on the same supply](docs/img/spa_2_noise.png)

The top trace is the noisiest of 64 captures with the LED blinking. The middle one is the average of
the 64. The bottom one is the top minus the middle: what is left is the noise. The top two look
alike, because the noise is small next to the chip's bursts; the bottom one shows it alone. Every
5 µs the noise steps up or down by about 45 mV at the oscilloscope: that is the LED switching.
The LED and the chip share the board's supply, so the trace moves each time the LED switches.

The LED does not know when the chip works, so its steps fall at a different place in each capture,
while the chip's pattern stays at the same place. To average captures, we add them sample by sample
and divide by how many there are. The chip's pattern is the same in every capture, so it stays as it
is. The noise goes up in some captures and down in others at the same moment, so most of it cancels
out: random noise added up 64 times grows only about √64 = 8 times, so the average keeps an eighth
of it. We measure the noise as rms (root mean square), a kind of average size of the wiggles: square
each sample of the noise, average the squares, and take the square root. Each capture with the LED
was 32 mV to 37 mV rms away from the average, 13 mV to 24 mV with the LED off, and the noise left in
the average of the 64 was about 4 mV rms.

### The filter

The LED blinks 100,000 times a second, so it steps every 5 µs and stays put in between: that is
slow. The chip's bursts come 8 million times a second, one every 125 ns, with faster wiggles inside
each burst. So a filter can take away the slow part and keep the fast part. spa.py uses a high-pass
filter, which lets the fast part through: it weakens what is slower than 0.5 MHz, anything that
repeats less often than once every 2 µs, and takes away almost all of what is slower than 0.3 MHz:

![The filter on the same capture](docs/img/spa_3_filter.png)

The steps are gone. The short spikes at each switch are fast, so the filter keeps them. After
the filter, each capture with the LED was 20 mV to 27 mV rms away from the average, instead of
32 mV to 37 mV.

### Lining up the captures

The oscilloscope takes a sample every 2 ns, on its own clock. The trigger edge comes from the chip,
so it can fall anywhere between two samples, and the chip's ticks fall at a slightly different place
among the samples in every capture. In 64 captures of the same attempt, the shifts spread over
2.3 ns, with a standard deviation of 0.6 ns. A standard deviation tells how much numbers spread
around their average. On a steep edge of the trace, even a shift of 1 ns changes the value of a
sample a lot, so captures that are not lined up blur their average.

![The same edge in 16 captures](docs/img/spa_4_align.png)

On the left, the same edge in 16 captures, as they came: they do not fall on top of each other.
spa.py lines up every capture with the first one; its output calls this the alignment. It uses the 2
µs right after the trigger, where the chip runs the same instructions in every attempt. It slides
the capture one sample at a time, up to 8 samples each way, keeps the shift where it matches the
first capture best over those 2 µs, and refines that shift to a fraction of a sample. Then it slides
the capture back, working out the values between two samples by drawing a straight line between
them. On the right, the same 16 captures after that. The median is the middle value once the numbers
are sorted (with an even count, halfway between the two in the middle). Lined up, the median capture
was 11.9 mV rms away from the average instead of 15.2 mV.

A ChipWhisperer can take its samples in step with the target's clock. NewAE calls this capture
synchronous to the target's clock, and says it helps attacks succeed at much lower sampling
frequencies than a conventional oscilloscope [7]. With an ordinary oscilloscope, we line the
captures up in software instead.

From here on, every figure shows the captures the way spa.py uses them: lined up, averaged
(16 captures for each attempt in the figures; spa.py starts with 1) and filtered.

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
that skips one instruction (2 ticks), an add (`subi r24, 0xFF`, which subtracts 255: in a byte that
is the same as adding 1) and a compare (1 tick each), and
the jump back (2 ticks). The tick counts come from the datasheet's instruction set summary [5],
and the instructions from the firmware itself: `avr-objdump -D -m avr5 password_8mhz.hex` lists
them. At 8 MHz, 10 ticks are 1.25 µs.

All the times in this lesson are for the 8 MHz build in this repository, made with avr-gcc
14.3.0. The 16 MHz build has a 34-tick pulse (2.125 µs), its right and wrong attempts move apart at
2.75 µs, and each right character adds 0.625 µs.

`sizeof(password)` counts the zero that ends the text too, so the loop also checks that the attempt
ends where the password does: only the whole password gets `OK`. The password is `dr3gcl4`. The
attack does not know it.

### A wrong and a right first character

![A wrong and the right first character](docs/img/spa_5_two_attempts.png)

Two attempts: "a" (wrong) and "d" (right). Here we use what we know of the password, to show the
idea. Until about 3.4 µs the two lines almost match: the
chip runs the same instructions. The small differences there come from the data: the character
it loads, and what the attempt before left in a register (see "Each right character shows up
later"). At 3.375 µs, 27 ticks after the trigger, the chip compares the first character with
the password's. From the next tick, 3.5 µs, it runs different instructions: with "d" it goes
round the loop again, and the lines move apart.

### Try every candidate

The password is made of `a` to `z` and `0` to `9`: 36 possible characters. For the first
position we try all 36, and also a reference: an attempt that can never be right, "~", which is not
one of the 36. Then we subtract the reference's trace from each candidate's trace, sample by
sample:

![Each candidate minus the reference](docs/img/spa_6_subtract.png)

The 35 wrong candidates stop where the reference stops, so their difference stays near zero,
with small bumps from the data. The right one, "d", does not.

### A score for each candidate

To let the computer choose, we give each candidate a score: how far its difference from the
reference goes from zero, up or down, added up over 8 µs. The difference of "d" lasts about 6 µs,
from 3.5 µs to about 9 µs in the figure above; after that, the two traces look the same again, and
more samples would add only noise. For the first character the attack does not know yet where the
difference starts, so spa.py adds up the 8 µs after the trigger, which hold most of it:

![The score of each candidate, first character](docs/img/spa_7_scores_first.png)

"d" scores 10.3 times the average wrong candidate: the figure divides each score by that average, so
10.3 is a ratio. To decide, spa.py takes the scores of the other 35 candidates, their average and
their standard deviation, and accepts the winner only when it stands more than 5 standard deviations
above the average of the wrong ones (the dashed line), so that a lucky wrong candidate does not win.
That count of standard deviations is the sigma that spa.py prints. If no candidate stands out that
far, it averages twice as many captures and tries again, up to 256, and then stops with an error.

### The next character

Now we know the first character. For the second one the reference is "d~" and the candidates
are "da" to "d9". The first character is right in all of them, so until the second check they
all run the same instructions. spa.py adds up the score over the 8 µs from the point where the last
right character showed up. It finds that point in the traces: the first sample from which the
winner's difference stays more than 5 standard deviations above the other candidates' for one tick:

![The score of each candidate, second character](docs/img/spa_8_scores_second.png)

"dr" wins, at 11.3 times the average wrong one. We go on like this, one position at a time.

### Each right character shows up later

![Each right character](docs/img/spa_9_each_character.png)

Each line is a right prefix minus its reference: "d" minus "~", "dr" minus "d~", and so on. Each
line looks like the one above moved 1.25 µs later: one more round of the loop, 10 ticks. The black
marks come from the code: 3.5 µs for the first character, plus 1.25 µs for each right character
before. The bumps near 3 µs, the same in every line, come from the attempt before. When a check
stops, a register keeps the last byte it compared: the zero that
ends the text after a right prefix such as "dr", and "~" after its reference "d~". In the next
attempt the loop loads the first character into that register, and the current depends a little on
how many 1 bits the register held before: the zero has none, "~" has six. We sent each attempt
16 times in a row, so the attempt before was the same one. When the whole password is right, the
chip answers `OK`, and the attack stops.

### The answer leaks too

The chip also hands its answer to its serial port 10 ticks later for each right character, so
the time of the answer can leak the password too, as in Kocher's timing attacks [8]. This lesson
looks only at the power.

### Run the SPA yourself

You need:

- An ATmega328P board with a 10 Ω shunt in the chip's supply, like the Notduino above. NewAE's CW304
  kit [1] comes with a 51 Ω shunt and no crystal: fit a 10 Ω resistor at R1, an 8 MHz crystal at Q1
  with two 22 pF capacitors at C8 and C9, and put no jumper on JP2, JP8 or JP9. You solder these
  parts, so you need a soldering iron and solder. A jumper is a small plastic cap that joins two
  pins: on JP2 it would short the shunt or join the chip's supply to the board's SMA connectors, and
  on JP8 and JP9 it would join the crystal to the board's 20-pin connector. The kit also has R5,
  51 Ω, in the supply before the shunt. With the firmware running, pin 7 of the chip (the T.VCC test
  point) should read 3.0 V or more: the chip can reset itself when its supply drops below 2.5 V to
  2.9 V. If it reads less, put a wire in R5's place. Before you add the LED of "Add the noise", put
  the wire there in any case: the LED's current goes through R5 too.
- The pickup: a Mini-Circuits T1-1T-X65+ transformer [18] with a 100 nF C0G capacitor ("The
  transformer" and "The capacitor" in "How it works" say what they do). The primary (pins 4 and 6;
  pin 6 is at the index mark on the body) goes across the shunt, with the capacitor in series in
  one of its legs. The secondary goes to an SMA connector: pin 3 to its center, pin 1 to its shell.
  Pins 2 and 5 stay unconnected. C0G, also called NP0, is a ceramic whose value stays put with
  temperature and time.
- The amplifier: an LNA module sold for 10 kHz to 3 GHz and 32 dB of gain, with SMA connectors.
  Ours takes 5 V from its USB-C socket. Power it from a USB hub that does not feed the USB-serial
  adapter, as we do: on our bench, plugging it into the adapter's hub reset the chip 3 times in 6.
- A 50 Ω coax cable from the amplifier's SMA to the oscilloscope's input connector, a BNC, and a
  50 Ω feed-through terminator for channel 1 (see "The amplifier and the 50 Ω load").
- An oscilloscope with an EXT trigger input, and a probe for the trigger. spa.py and cpa.py drive
  the Siglent SDS1202X-E, over USB or the LAN; we have tried it on firmware 1.3.28 only. With
  another oscilloscope you write its driver in Python first:
  [rfsnitch/scopes/template.py](rfsnitch/scopes/template.py) says what it needs.
- A USB-serial adapter that works at 3.3 V, with a DTR pin, and a 100 nF capacitor for DTR ("The
  capacitor" says why): the Notduino's serial header has none. If the adapter has a
  switch or a jumper for 3.3 V and 5 V, set it to 3.3 V: a pin of the chip may not see more than its
  supply plus 0.5 V [5].
- Jumper wires, USB cables for the adapter, the amplifier and the oscilloscope, and a USB hub for
  the amplifier that does not feed the USB-serial adapter.
- Optional, for the noise: a Bus Pirate 6 [6] and a red LED.
- Programs: Git (https://git-scm.com/), Python 3.11 to 3.15 (https://www.python.org/downloads/, we
  use 3.14), avrdude [9] and, on Windows, Zadig [11]. To build the firmware yourself, avr-gcc and
  AVR-LibC [10].

We run it on Windows 11. The code is written for Linux and macOS too, but we have not run it on them
yet. On Windows, type the commands below in PowerShell or the Command Prompt: Git Bash drops the
backslashes of `venv\Scripts\python`.

#### Get the code

```
git clone https://github.com/therealdreg/rfsnitch
cd rfsnitch
```

Without Git, GitHub's Code button, Download ZIP, gives the same files: unzip it and go into its
folder, `rfsnitch-main`. Every step below starts in that folder, the one with `requirements.txt` and
`spa.py`, which we call the `rfsnitch` folder.

#### Install the Python packages

Check Python first: `python --version` must print 3.11 to 3.15. If Windows answers "Python was not
found", use `py` in place of `python`: `py --version`, and `py -m venv venv` as the first line
below. Then:

```
python -m venv venv
venv\Scripts\python -m pip install -r requirements.txt
```

A venv is a folder with its own Python and packages, so this project changes nothing in your main
Python. pip, Python's package installer, ends with `Successfully installed` and the names of the
packages; a notice about a newer pip does no harm. On Linux and macOS, check that
`python3 --version` prints 3.11 to 3.15, then run `python3 -m venv venv` and
`venv/bin/python -m pip install -r requirements.txt` (Ubuntu needs `sudo apt install python3-venv`
first). From here on, every command runs the Python in that venv: `venv\Scripts\python` on Windows,
`venv/bin/python` on Linux and macOS.

#### Wire it

Wire everything with all the USB cables unplugged. On the Notduino, the pins come from its schematic
[1]:

| From | To |
|---|---|
| The trigger probe's tip, with the probe in the oscilloscope's EXT input | PC0: the pin marked 0 on JP3, or the T.TRIG test point (A0 on an Arduino) |
| The trigger probe's ground clip | GND |
| The USB-serial adapter's TX | JP4 pin 4, RXD, the chip's RX |
| The adapter's RX | JP4 pin 3, TXD, the chip's TX |
| The adapter's GND | JP4 pin 1, GND |
| The adapter's DTR, through the 100 nF capacitor | JP4 pin 5, RST, the chip's RESET |
| The adapter's 3.3 V, if it powers the board as on our bench | JP4 pin 2, 3V3 |
| The pickup's primary, with its capacitor | Across the shunt, R1: JP2 pins 1 and 2 are its two ends |
| The amplifier's input, RFin on ours | The transformer's SMA |
| The amplifier's output, RFout on ours, by the coax cable | Channel 1, through the 50 Ω terminator |
| The oscilloscope's USB port, at the back | The PC |

TX sends and RX receives, so they cross. RESET restarts the chip, and spa.py and avrdude switch DTR
to restart it. The trigger probe's ground clip is joined to the oscilloscope's ground: put it on GND
only. Its 1X/10X switch can stay in either position (at 10X the probe divides the voltage by 10):
both trigger at the level spa.py sets. Screw on both of the amplifier's cables before you plug in
its USB-C, and never plug or unplug them while it has power: its seller forbids it.

#### Load the firmware

The two builds are ready in [firmware/password/](firmware/password/), with the password `dr3gcl4`:
`password_8mhz.hex` for a chip at 3.3 V with an 8 MHz crystal, like ours, and `password_16mhz.hex`
for a 5 V board at 16 MHz, such as an Arduino UNO with a shunt added. The 16 MHz build has run only
in a simulator so far, and the steps here are for the Notduino. They also hold AVR-LibC's start-up
and watchdog code, under its own license
([firmware/AVR-LibC-LICENSE.txt](firmware/AVR-LibC-LICENSE.txt)).

A bootloader is a small program kept in the chip that loads new firmware through the serial port. If
the chip has the Arduino bootloader, avrdude [9] loads the firmware through the USB-serial adapter,
which restarts the chip through DTR. On Windows, take the Windows x64 zip from avrdude's releases
page (we used version 8.3), unzip it, and type the full path of its `avrdude.exe` in place of
`avrdude` below, or add its folder to PATH, the list of folders where Windows looks for programs.
COM5 is an example: put your adapter's port in its place. To find it on Windows, open Device
Manager, Ports (COM & LPT), and unplug and plug in the adapter: the line that goes away and comes
back is yours. On Linux it looks like `/dev/ttyUSB0`, on macOS like `/dev/cu.usbserial-XXXX`. From
the `rfsnitch` folder:

```
cd firmware\password
avrdude -c arduino -P COM5 -b 57600 -p m328p -D -U flash:w:password_8mhz.hex:i
cd ..\..
```

On Linux and macOS the folders are `firmware/password` and `../..`. When it works, avrdude ends with
`454 bytes of flash verified` and `Avrdude done.  Thank you.`. An
`Error: programmer is not responding` line and a `Warning: attempt 1 of 10: not in sync` line
before them do no harm. If it gives up after its 10 attempts, check the port, the wires and the DTR
capacitor; if they are right, the chip may have no bootloader. On an Arduino UNO the line is
`avrdude -c arduino -P COM5 -b 115200 -p m328p -D -U flash:w:password_16mhz.hex:i`.

Without a bootloader, use an ISP (in-system programming) programmer such as a USBasp [19], wired to
the board's ISP header (JP6 on the Notduino) as its own guide says. The USBasp's readme says that
without a level converter it can program only 5 V boards, so let it power the board at 5 V through
JP6, as we did: on its original design, the Power target jumper does that. Take the USB-serial
adapter's wires off JP4 first, and put them back once the USBasp is off the board: through those
wires the USBasp's 5 V would reach the adapter. Fuses are settings kept in the chip apart from the
program, such as which clock it runs from.
**This command writes the chip's fuses and erases the whole flash, a bootloader too**: lfuse 0xFF
runs the chip from its crystal, so write it only with the crystal in place, and hfuse 0xD9 starts
the chip at the firmware, with no bootloader.

```
avrdude -c usbasp -p m328p -B 125 -U efuse:w:0xFD:m -U hfuse:w:0xD9:m -U flash:w:password_8mhz.hex:i -U lfuse:w:0xFF:m
```

If avrdude says it cannot set the SCK period, the USBasp has an older firmware: close its slow clock
jumper for a new chip.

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

#### Check the chip

The chip talks at 38400 baud (bits a second), 8N1: 8 data bits, no parity bit and 1 stop bit. To
check it, open the port in a serial terminal, a program that shows what the chip sends and sends
what you type. pySerial, which the Python packages installed, has one:

```
venv\Scripts\python -m serial.tools.miniterm COM5 38400
```

Opening the port restarts the chip. Wait for it to print `password` and then `pw: `, about 2 s
later: until then its bootloader reads what you type. Type a password and press Enter (nothing shows
while you type), and it answers `OK` or `FAIL`. Ctrl+] closes the terminal. Close it before you run
avrdude or spa.py: on Windows only one program at a time can open a serial port; on Linux and
macOS two can, and then each may get only part of what the chip sends.

#### Let Python reach the oscilloscope

- spa.py and cpa.py set up the oscilloscope themselves, but leave two settings of its trigger menu
  alone: keep Coupling at DC and Noise Reject at Off, as in the second photo of "The bench".
- Over USB on Windows, the oscilloscope needs the WinUSB driver, which takes the place of the driver
  that NI-VISA (National Instruments' software for instruments) uses. Zadig [11] installs it. Pick
  the oscilloscope in its list by its USB ID, the two numbers a USB device gives for its maker and
  its model. spa.py and cpa.py look for F4EC or F4ED as the first one; ours reads F4ED EE3A, the
  62701 and 60986 of the run below written in hexadecimal. If it is not in the list, choose Options,
  List All Devices. Never pick another device, such as the keyboard or the USB-serial adapter:
  WinUSB would replace that device's driver too, and the device would stop working until you put
  its driver back in Device Manager.
- Over USB on Linux, a udev rule (a file that tells Linux who may open a device) lets a normal user
  open it, and the dialout group the serial port; spa.py and cpa.py print both when they need them.
- Over the LAN, give its address, for example `--scope 192.168.1.50` to spa.py and cpa.py and
  `--lan 192.168.1.50` to findscope.py, or put it in the `RFSNITCH_SCOPE_LAN` environment variable
  (in PowerShell, `$env:RFSNITCH_SCOPE_LAN = "192.168.1.50"`). The PC and the oscilloscope must be
  on the same network.

`venv\Scripts\python findscope.py` says which oscilloscope it found and how, in a line like the
first line of the run below. When it finds none, its message ends with what to check.

#### Add the noise (optional)

The LED adds the noise of "Noise, and why we average"; the run below found the password with the LED
off. Wire the LED as that section says, plug the Bus Pirate 6 into the PC, and open its terminal in
a serial terminal: it shows up as two serial ports, and its terminal is the one that answers when
you press Enter. If it first asks about VT100 color mode, answer `n`. Then type the text after each
`>` and press Enter: `m dio`, `W 3.3`, `G 7`, then `100kHz` and `50%` when it asks. The other lines
are its answers. We used the Bus Pirate firmware of its main branch at commit e348f3c:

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

#### Run the attack

From the `rfsnitch` folder:

```
venv\Scripts\python spa.py --port COM5
```

Put your port in place of COM5; on Linux and macOS, run `venv/bin/python` with a port like
`/dev/ttyUSB0` or `/dev/cu.usbserial-XXXX`. This is a real run on the bench above, with the LED off:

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

The two `auto offset` lines come first: spa.py takes a few captures, sees how far the signal goes up
and down, and moves the oscilloscope's offset so that the signal sits in the middle of what it can
record, whichever way the transformer is connected. Then comes one line for each position of the
password, counted from 0: position 0 is the first character. M is the number of captures averaged
for each attempt, and sigma counts the standard deviations by which the winner stands above the
others. The 259 captures are 7 positions of 37 attempts each, the reference and the 36 candidates.

With the LED blinking at 100 kHz, the winners stood
5.6 to 8.3 sigma above the others, against 21.0 to 33.7 with the LED off. That was still enough
at M = 1, and the password came out in 37 s; in an earlier run with the LED, the first position
needed M = 2.

If it does not work:

- Ctrl+C stops a run after the capture in progress.
- If the `auto offset` line ends with a warning that the traces span only a few codes, check the
  pickup and the amplifier's power.
- If spa.py says there is no trigger, check the probe on PC0 and on EXT.
- If M keeps doubling, check the cables and the amplifier's power: in the runs of this README, M
  stayed at 1 or 2.

spa.py does all the steps above:

1. It finds the oscilloscope, resets the chip and waits for its `password` line.
2. It sets up the oscilloscope: channel 1 at 0.2 V per division, with its 20 MHz bandwidth limit
   on, 14,000 samples at 500 MSa/s from 4 µs before the trigger to 24 µs after it, and the trigger
   on EXT, rising, at 0.15 V. It centers the offset on a few captures of the target.
3. For each position it captures the reference and the 36 candidates, M times each (M is 1 to
   start with). It lines up each capture, averages the M captures of each attempt, filters the
   average and gives each candidate its score over 8 µs.
4. It keeps the winner when it stands more than 5 standard deviations above the others; if not,
   it doubles M and tries the position again.
5. It stops when the chip answers `OK`.

`--averages M` starts with more captures per attempt, `--raw` leaves out the alignment and the
filter, and `--save FILE` keeps the averaged traces of each position in a new NumPy file.
`venv\Scripts\python spa.py --help` lists the others.

## CPA: an AES key from many power traces

Eric Brier, Christophe Clavier and Francis Olivier described CPA in 2004 [13], and compared it
with the DPA of Kocher, Jaffe and Jun [3]. In the SPA lesson the path of the code gave the
password away. Our AES code encrypts with the same instructions whatever the key and the plaintext
are, so its path gives nothing away. What the key changes is the data the chip moves, and the data
changes the chip's current a little: too little to read in one capture. So we capture the chip
encrypting many random messages, and let statistics find the key. Each message is different on
purpose: the attack looks for the current going up and down with the data, and with the same message
every time the data would never change.

In this lesson the chip encrypts with AES-128 and a key that the attack does not know, and we find
all 16 bytes of the key, one byte at a time.

### AES in a few lines

AES-128 [14] turns a 16-byte message, the plaintext, into a 16-byte ciphertext, with a 16-byte key.
It keeps the 16 bytes in a grid of 4 rows and 4 columns, filled one column at a time: bytes 0 to 3
make the first column, bytes 4 to 7 the second, and so on. It works on them in 10 rounds. Before
round 1, AddRoundKey XORs each byte of the plaintext with the byte of the key in the same place. XOR
(exclusive or) compares two bytes bit by bit: a bit of the result is 1 where the two bits differ.
Round 1 starts with SubBytes, which replaces each byte with its entry in a fixed table of 256 bytes,
the S-box. Then ShiftRows leaves the first row, bytes 0, 4, 8 and 12, where it is, and moves the
second row one place to the left, the third row two places and the fourth row three: a byte that
goes out on the left comes back in on the right. MixColumns mixes the four bytes of each column,
and AddRoundKey XORs in the next round key, 16 bytes that AES makes from the key for each round.
The other rounds repeat these steps, and the last one leaves out MixColumns.

So after SubBytes, byte 0 of the chip's data is:

```
Sbox(plaintext[0] XOR key[0])
```

That value depends on one byte of the plaintext, which we send, so we know it, and one byte of the
key. One byte has only 256 possible values, so we can try them all, one key byte at a time. The
whole key has 2^128 possible values, a number with 39 digits: far too many to try.

### The firmware

[firmware/aes/](firmware/aes/) has our own AES-128 in C, [aes128.c](firmware/aes/aes128.c), written
to be read, and the program around it, [aes.c](firmware/aes/aes.c). It prints `aes` once, then
`pt: `. Send it a line of 32 hexadecimal digits, the 16 bytes of a plaintext, and it answers with
the ciphertext, also in 32 hexadecimal digits; it skips an empty line, and answers `ERR` to any
other line. Just before it encrypts, it raises PC0 for 2.25 µs, the trigger, as the password
firmware does. All the times in this lesson are for the 8 MHz build.

Its S-box is the standard's table, its steps follow sections 5.1 and 5.2 of the standard [14], and
it computes MixColumns the way the AES proposal shows for 8-bit processors [15]. We checked it
against NIST's 284 known answer tests for AES-128 [16], inputs whose right outputs NIST publishes,
the example in Appendix B of the standard, and 100,000 random keys and plaintexts against another
AES library, PyCryptodome [17]: every answer was right. We also ran the .hex files in a cycle
simulator, a program that executes the chip's instructions and counts every tick: 200 random
plaintexts each, every ciphertext right, and every encryption of the 8 MHz build took the same
5,648 ticks from the trigger to the first byte of the answer.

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

Inside the chip, each bit travels as the voltage on a tiny wire, and changing that voltage takes a
little current. In the simplest model, each 1 bit the chip moves takes a little more current than a
0, so the current follows the number of 1 bits in a byte, its Hamming weight: 0 for 0x00, 4 for 0x0F
and 8 for 0xFF. Brier et al. count the bits that change from an earlier value, the Hamming distance;
counting the 1 bits is the case where that earlier value is 0 [13]. Our attack counts the 1 bits,
and the figure below shows that this works on our chip.

![The power follows the data](docs/img/cpa_2_power_follows_data.png)

Here we cheat once, to show the idea. We know the key, so for each of 1,000 captures we work out
byte 0's S-box result and count its 1 bits. Each dot is one capture: its count of 1 bits, and the
value of its trace at 31.53 µs, where the right guess correlates most, about four ticks after the
chip looks up byte 0. The red line joins the average of each column: each 1 bit makes the dip about
20 mV deeper. Our traces are upside down, so more current makes a deeper dip. Most captures land in
the middle columns: of the 256 values of a byte, 70 have four 1 bits, and only one has none.

Around the average of their column, the dots spread with a standard deviation of 19.5 mV: the noise
is as big as the difference one bit makes. That is why one capture cannot tell you the bits. Many
captures can: each red dot is the average of one column, and in an average the noise cancels out, as
in the SPA lesson (see "Noise, and why we average"), while the step of about 20 mV for each bit
stays. The attack cannot average all its captures as the SPA did, because each capture has its own
plaintext, and that average would wash out the data too. It keeps every capture and compares them
with its guesses.

### Guess, predict, compare

The attack does not know the key, so it guesses. For a guess of key byte 0, say 0x00, it predicts
the 1 bits in each capture: the 1 bits of Sbox(plaintext[0] XOR 0x00). If the guess is right, the
predictions are the real counts, and the traces follow them as in the figure above. If it is wrong,
the predictions are other numbers, and the traces do not follow them.

For one guess and one moment of the capture, the attack makes two lists, with one number for each
capture: what the guess predicts for that capture, and the value of its trace at that moment. Drawn
as dots, they look like the figure above, with the guess's predictions in place of the real counts.
The correlation coefficient, r, measures how well the two lists go up and down together: 1 when the
dots lie on a rising straight line, -1 when they lie on a falling one, near 0 when the two lists
have nothing to do with each other. Brier et al. call it the correlation factor [13]; it is better
known as Pearson's correlation coefficient. The attack has no simulator, so it does not know when
the chip handles byte 0: cpa.py works out r at every one of the 17,500 samples, for each of the 256
guesses.

![The correlation of each guess](docs/img/cpa_3_correlation.png)

The right guess, 0x64 (the letter "d"), reaches -0.82 at 31.53 µs. It is negative because our traces
are upside down: more current makes a deeper dip. Right after the dip the trace swings back up, and
there, at 31.60 µs, the right guess reaches +0.60. The sign changes from one moment to the next, so
cpa.py looks at the size of the correlation, |r|; that way it also works with the transformer either
way round. The right guess reaches -0.75 again at 50 µs, while MixColumns works on the column of
four bytes that holds byte 0.

The 255 wrong guesses (gray) stay within about 0.25 of zero. Part of that comes by chance: with
1,000 captures and 17,500 samples, a wrong guess finds a little correlation somewhere. With fewer
captures chance gives more: with the 200 traces of the run in "Run the CPA yourself", the best wrong
guess of byte 0 reached 0.40. Part comes from other values the chip handles. Near 8 µs, where the
chip XORs the plaintext byte with the key byte, the predictions of some wrong guesses resemble that
XOR a little. Near 31 µs and 50 µs, where the right guess peaks, they resemble the right predictions
a little (see "Why after the S-box").

### The right guess stands out

![The largest |r| of each guess](docs/img/cpa_4_guesses.png)

For each guess cpa.py keeps the largest |r| anywhere in the capture, and picks the guess with the
largest of all. For byte 0 that is 0x64, at 0.82; the best wrong guess, 0x90, reaches 0.25.

### Why after the S-box

The XOR before the S-box leaks even more: the 1 bits of plaintext[0] XOR key[0] reach |r| = 0.965 at
8.53 µs. But for that value the guess with every bit flipped, 0x9b, predicts exactly 8 minus the
right count, so its |r| is exactly the same, 0.965, and the attack cannot tell the two apart. A
guess one bit away from the right one predicts counts that differ by just 1, and reaches 0.70 to
0.78. The S-box scrambles its input: flip one bit of the input and, on average, about 4 of the 8
bits of the output change. So the predictions of a wrong guess hardly resemble the right ones: for
any key, their correlation with the right ones is between -0.23 and +0.19.

### Every byte has its moment

cpa.py does the same for each of the 16 key bytes: plaintext byte 1 for key byte 1, and so on.

![Each byte leaks when the chip works on it](docs/img/cpa_5_each_byte.png)

Each row is the correlation of the right guess of one byte. Each row has its own vertical scale, so
that its peak fills the row: the number next to it is its real peak, from 0.33 for byte 1 to 0.89
for byte 12, so the heights of the rows cannot be compared. The marks come from the cycle simulator:
when the chip looks up the byte in the S-box, when it stores the result in memory, and when
MixColumns reads it again. Bytes 0, 4, 8 and 12 stay where they are in ShiftRows, so the chip stores
them right after the lookup. It keeps the others in its registers until it stores them in their new
places, from 43.5 µs to 46.25 µs. Six bytes peak within 0.3 µs after a mark. The others peak later,
up to 6.5 µs after their last mark: the simulator marks only the loads and stores, and the chip also
uses the values inside its registers. cpa.py takes whichever moment leaks most. That is why the
capture goes on to 65 µs: cut at 44 µs, right after the lookups, the same captures gave no key, even
all 1,000 of them, with six bytes still wrong.

Byte 1 leaks least: with all 1,000 captures, its right guess reaches 0.33, and the best wrong guess
0.26.

### How many captures

In our runs, with cpa.py's alignment and filter, the whole key took from 100 to 850 captures, a few
hundred most of the time, depending on luck and on the noise. After every 50 new captures, cpa.py
runs the attack on all the captures so far. It stops as soon as the key it found encrypts the first
plaintext to the ciphertext the chip answered: if that works, the key is right, and nobody had to
know it in advance.

![How many captures it takes](docs/img/cpa_6_how_many.png)

How many captures the attack needs depends on luck, on which captures come first. So we captured
three sets of 1,000, two with the LED off and one with it blinking at 100 kHz, and ran cpa.py's
attack on each set 20 times, each time with the captures in a new random order. Each line of the
figure is the average, over the 20 orders, of how many key bytes were right: it reaches 16 only when
every order has the whole key. Most bytes come out quickly: with 100 captures, about 15 of the 16
were right with the LED off.

For the whole key, cpa.py needed a median of 250 captures with the LED off, from 100 to 550
depending on the order. The second set needed 300, from 150 to 850, and the set with the LED
blinking 250, from 150 to 450. So these medians cannot say whether the LED slows the attack: the
two sets with the LED off differ from each other as much as from the set with the LED blinking. In
both bench runs of "Run the CPA yourself", byte 1, the second byte (they are counted from 0), was
the last to come out: at 200 captures with the LED off, and at 650 with the LED blinking. The 20
orders shuffle the same 1,000 captures, so they share that set's noise: a new run brings new noise
and can need more, as the bench run with the LED blinking did, 650 against the 450 of the worst
order.

The LED's noise is mostly slow, and the filter takes most of it away (see "The filter" in the SPA
lesson). With the LED blinking, a typical capture, the median one, was 38.5 mV rms away from the
average before the filter and 27.6 mV after it, against 22.4 mV and 21.1 mV with the LED off. The
dashed lines are the first set with the LED off and the set with the LED blinking, as they came,
with `--raw`, which leaves out both the alignment and the filter. With the LED blinking, the median
went up to 350 captures, from 200 to 950, and at 100 captures only about 9 bytes were right instead
of 14. With the LED off, the alignment and the filter helped less: the first set needed a median of
250 against 300 with `--raw`, and the second 300 against 300. So they help most when the LED
blinks. At 250 MSa/s a sample is 4 ns. To line up, the captures moved by up to 6.3 ns in the first
set with the LED off, 4.9 ns in the second and 6.6 ns with the LED blinking. The trigger edge
falling between two samples explains a shift of up to one sample, 4 ns (see "Lining up the
captures"); we have not measured where the rest comes from.

### The place of the right guess

To follow an attack while the captures add up, sort the 256 guesses of a key byte by their largest
|r|, from the largest down, and find the place of the right one, counted from 0: the number of
guesses ahead of it. That place is the partial guessing entropy, PGE, partial because it looks at
one byte, a part of the key; we count it as ChipWhisperer's analyzer does [21]. Its name comes from
the guessing entropy, which J. L. Massey defined in 1994 [23] and Standaert, Malkin and Yung use to
rate side-channel attacks: the average number of key candidates still to try after an attack [22].
A PGE of 0 means the guess with the largest |r| is the right one, and that is when a byte counts as
right in the figure above. Only someone who knows the key can work it out, so it is for studying an
attack: cpa.py does not know the key, and checks the whole key with a plaintext and its ciphertext
instead.

![The place of the right guess](docs/img/cpa_7_pge.png)

The figure follows the 16 key bytes in the first set with the LED off and in the set with the LED
blinking, with the captures in the order they were taken. We worked the places out every 10
captures up to 100, every 25 up to 200 and every 50 up to 1,000. With 10 captures the right guesses
are anywhere in the list: their places average 78 with the LED off, already below the 127.5 that
random guesses would average (halfway between places 0 and 255), and 130 with the LED blinking.
With few captures a place jumps around by chance, then the places fall. Byte 1 is the slowest in
both sets. With the LED off it is at 0 from 175 captures on. With the LED blinking it reaches 0 at
175, slips back to place 3 at 250, barely visible in the figure, and is at 0 again from 300 on.

### Run the CPA yourself

Get the code, install the Python packages, wire the board and let Python reach the oscilloscope as
in "Run the SPA yourself". Then:

#### Load the firmware

The two builds are ready in [firmware/aes/](firmware/aes/), with the key `dr3gcl4-40c3-key`:
`aes_8mhz.hex` and `aes_16mhz.hex`, for the same boards as the password builds. As with the password
firmware, they also hold AVR-LibC's start-up and watchdog code, under its own license. With the
Arduino bootloader, from the `rfsnitch` folder:

```
cd firmware\aes
avrdude -c arduino -P COM5 -b 57600 -p m328p -D -U flash:w:aes_8mhz.hex:i
cd ..\..
```

On Linux and macOS the folders are `firmware/aes` and `../..`. When it works, avrdude ends with
`2260 bytes of flash verified` and `Avrdude done.  Thank you.`. On an Arduino UNO, load
`aes_16mhz.hex` at 115200 instead; the 16 MHz build has run only in the cycle simulator so far.
Without a bootloader, use the USBasp as "Run the SPA yourself" says, with `aes_8mhz.hex` in place of
`password_8mhz.hex`: the command writes the fuses and erases the whole flash too.

To build them yourself, in `firmware/aes/`, `make` writes both .hex files again, and
`make KEY=abcdefghij012345` builds them with another key, of 16 characters from `a` to `z`, `0` to
`9` and `-`. Without make, run these four lines there, with your key in place of `dr3gcl4-40c3-key`:

```
avr-gcc -mmcu=atmega328p -O2 -Wall -Wextra -std=gnu11 -DKEY=dr3gcl4-40c3-key -DF_CPU=8000000UL -o aes_8mhz.elf aes.c aes128.c
avr-objcopy -O ihex -R .eeprom aes_8mhz.elf aes_8mhz.hex
avr-gcc -mmcu=atmega328p -O2 -Wall -Wextra -std=gnu11 -DKEY=dr3gcl4-40c3-key -DF_CPU=16000000UL -o aes_16mhz.elf aes.c aes128.c
avr-objcopy -O ihex -R .eeprom aes_16mhz.elf aes_16mhz.hex
```

The chip talks at 38400 baud, 8N1. Check it as in "Check the chip": it prints `aes` and then `pt: `;
wait for `pt: `. Type 32 hexadecimal digits and press Enter (nothing shows while you type), and it
answers the ciphertext. With the key above, 32 zeros give `b55522f3dd5d9d20324cd8b80f508af8`.

#### Run the attack

From the `rfsnitch` folder:

```
venv\Scripts\python cpa.py --port COM5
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
With 200 traces, chance gives the wrong guesses more correlation than with 1,000: the best wrong
guess of each byte reached 0.34 to 0.42 here. The key bytes are the characters of
`dr3gcl4-40c3-key`: 0x64 is "d", 0x72 is "r", and so on. With the LED blinking at 100 kHz, the next
run found the key with 650 traces, in 110 s.

cpa.py does all the steps above:

1. It finds the oscilloscope, resets the chip and waits for its `aes` line.
2. It sets up the oscilloscope: channel 1 at 0.2 V per division, 20 MHz bandwidth limit, 5 µs per
   division and 14,000 points. The SDS1202X-E then samples at 250 MSa/s over its 14 divisions,
   70 µs, which makes 17,500 samples, from 5 µs before the trigger to 65 µs after it. The trigger is
   on EXT, rising, at 0.15 V. It centers the offset on a few captures of the target.
3. It sends a new random plaintext for each capture, and keeps the trace with its plaintext and the
   chip's ciphertext. It lines up each capture with the first one and filters it.
4. Every 50 captures it runs the attack on all the captures so far, and stops as soon as the key
   checks out, or at 1,000 captures.

`--traces N` uses at most N traces, `--every N` runs the attack every N traces, `--raw` leaves out
the alignment and the filter, `--save FILE` keeps the traces in a new NumPy file, and `--load FILE`
runs the attack again on such a file, with no oscilloscope or chip. Ctrl+C stops a run after the
capture in progress. `venv\Scripts\python cpa.py --help` lists the others.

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
5. Microchip, "ATmega48A/PA/88A/PA/168A/PA/328/P Data Sheet", DS40002061B, 2020: the overview, the
   crystal oscillator, the absolute maximum ratings and the instruction set summary.
   https://www.microchip.com/en-us/product/ATmega328P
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
18. Mini-Circuits, "Plug-In RF Transformer T1-1T-X65+", data sheet, REV. C.
    https://www.minicircuits.com/pdfs/T1-1T-X65+.pdf
19. T. Fischl, USBasp, and its Readme.
    https://www.fischl.de/usbasp/ and https://www.fischl.de/usbasp/Readme.txt
20. P. Kocher, J. Jaffe, B. Jun, P. Rohatgi, "Introduction to differential power analysis",
    Journal of Cryptographic Engineering 1(1), 2011, pp. 5-27, open access, section 2.
    https://doi.org/10.1007/s13389-011-0006-y (a copy is in [stuff/](stuff/))
21. NewAE Technology, ChipWhisperer, software/chipwhisperer/analyzer/cpa.py: _pge() and
    _calc_sort_and_rank().
    https://github.com/newaetech/chipwhisperer/blob/94ce5abf010ba276d879042601c2e3ca133a5be0/software/chipwhisperer/analyzer/cpa.py
22. F.-X. Standaert, T. G. Malkin, M. Yung, "A Unified Framework for the Analysis of Side-Channel
    Key Recovery Attacks", Advances in Cryptology, EUROCRYPT 2009, LNCS 5479, Springer, 2009,
    pp. 443-461, section 3.1. https://doi.org/10.1007/978-3-642-01001-9_26 (extended version:
    https://eprint.iacr.org/2006/139)
23. J. L. Massey, "Guessing and Entropy", Proceedings of the 1994 IEEE International Symposium on
    Information Theory, Trondheim, Norway, June 1994, p. 204.
    https://doi.org/10.1109/ISIT.1994.394764

To read more:

- S. Mangard, E. Oswald, T. Popp, "Power Analysis Attacks: Revealing the Secrets of Smart
  Cards", Springer, 2007: chapter 5 for SPA, chapter 3 for the power models and chapter 6 for
  CPA. https://doi.org/10.1007/978-0-387-38162-6

spa.py and cpa.py are built on NumPy, PyVISA and PyVISA-py, PyUSB, libusb, libusb-package and
pySerial.
