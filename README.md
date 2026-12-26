# rfsnitch

rfsnitch teaches side-channel power analysis from scratch: how to read a secret out of a chip from
the electric current it draws. That current rises and falls with everything the chip does, also when
it works on a secret. In the first lesson, SPA, you take a password out of a chip. In the second,
CPA, you take an AES key, the secret number the chip encrypts messages with. You need no background
in electronics, but you will solder a board.

![Seven traces, one for each character of the password](docs/img/probe_spa_9_each_character.png)

The first lesson in one picture, from our bench. The chip checks a password one character at a time
and stops at the first wrong one. Each red line is what we recorded in an attempt whose last
character is right, minus what we recorded with a wrong one there, its reference. The line starts to
move at its black mark, right after the chip compares that character, and each mark stands 1.25 µs
(millionths of a second) later than the one above it. With a wrong character the line would stay
almost flat, so the chip gives its password away: `dr3gcl4`. The small bump near 3 µs, the same in
every line, says nothing about the character.

A small resistor in the wire that feeds the chip turns the current into a voltage, and an
oscilloscope, an instrument that draws a voltage against time, records it. Both lessons use a plain
oscilloscope probe, the lead that joins the instrument to the board, on NewAE's Notduino board [1].
Then you run the same attacks through our pickup: a capacitor and a small RF transformer across the
resistor. The transformer, a Mini-Circuits T1-1T-X65+, is two separate coils of wire, and only
changes in the voltage get from one to the other. RF means radio frequency: these transformers are
made for radio signals, which change fast, as the chip's current does. When the voltage that feeds
the whole board goes slowly up and down, very little of that gets through the transformer, while the
probe of the lessons sees it. The transformer is the snitch in our name: a snitch tells other
people's secrets. Later parts run the chip twice as fast and try a differential probe, which has two
tips. Real boards, more transformers and RF probes of our own will follow.

This is the course of our talk "Breaking AES for the Price of a Kebab" ("Our talk at 40C3"). AES, a
standard way to encrypt, is not broken: the chip that runs it gives the key away. The kebab pays for
the pickup's two parts. The oscilloscope, its probes, the board and the tools cost extra. NewAE
lists the board's kit as discontinued, and our programs drive one oscilloscope, the Siglent
SDS1202X-E, so read the section [You need](#you-need) before you buy anything. On a ready bench the
attacks are quick: in the runs that the two lessons print, 140 s for the password and 50 s for the
key. Building the bench takes longer.

Attack only boards of your own, or with the owner's permission.

ChipWhisperer is NewAE's project for attacks like these: boards that record a chip's power in place
of an oscilloscope, and lessons to learn with them. Some of our ideas come from it: two of its
lessons [2], [3] and its program that looks for the key [4]. "Prior work, and what rfsnitch adds"
gives them their credit and says what is new here. The code and the firmware source are our own,
under the MIT license.

## Where to start

The two lessons, and all you need to follow them, come first and take less than half of this page.
The rest is for later, and you can leave it out. Whatever you pick in this table, first read the
short list of the next section, [Words you will meet](#words-you-will-meet): the other parts use its
words.

| You want to | Read |
|---|---|
| Understand the two attacks, with no hardware | [How it works](#how-it-works), then [the SPA lesson](#spa-a-password-from-the-power-trace) and [the CPA lesson](#cpa-an-aes-key-from-many-power-traces). Leave out "Run the SPA yourself" and "Run the CPA yourself" |
| Run both attacks with an oscilloscope and its two probes | [How it works](#how-it-works), [The oscilloscope's ground](#the-oscilloscopes-ground) and [With only an oscilloscope](#with-only-an-oscilloscope), step by step, then the two lessons |
| Run them through our pickup too | The lessons first, then [What to buy first](#what-to-buy-first) and [The pickup: a transformer and a capacitor](#the-pickup-a-transformer-and-a-capacitor) |
| Protect a chip | The lessons first, then [How to stop these attacks](#how-to-stop-these-attacks) |
| Cure a run that fails | [If spa.py does not find the password](#if-spapy-does-not-find-the-password) or [If cpa.py does not find the key](#if-cpapy-does-not-find-the-key), then [Setup problems we met](#setup-problems-we-met) |
| Try a board that was not built for this | Both lessons and our pickup first, then [To do: real targets](#to-do-real-targets) |

Four parts are experiments of ours, and you need them neither for the lessons nor for the pickup:
[Experiments with the probe](#experiments-with-the-probe), [The parasite
radio](#the-parasite-radio), [At 16 MHz and 5 V, as on an Arduino
UNO](#at-16-mhz-and-5-v-as-on-an-arduino-uno) and [A differential probe: NewAE's
CW501](#a-differential-probe-newaes-cw501).

A name in double quotes, such as "The probes", is the title of a section of this page. If you only
read, go on. If you are doing a step with your hands and a section says how to do it, read that
section first, and leave the other names for later. To find a section, open the outline, the small
list icon at the top right of this text, and click the title. A number in square brackets, such as
[1], is a source, listed in [References](#references).

## Words you will meet

This short list is enough to start. The other words are folded away below it, by subject. Come back
when a word stops you, and click a line with a small triangle to open it. You do not need to learn
them first. Numbers are written the English way: 1,000 is a thousand, and 1.25 is one and a quarter.

- The chip is an ATmega328P, a microcontroller: a small computer in one chip. The program inside it
  is its firmware. The target is the chip on its board.
- Think of water in a pipe. Voltage is the pressure: the electric push between two points, in volts
  (V). 1 mV is a thousandth of a volt.
- Current is the flow: how much electric charge, the water of that pipe, goes through a wire each
  second, in amperes (A). 1 mA is a thousandth of an ampere. Power is voltage times current, in
  watts (W).
- A supply feeds a circuit, as a battery does. Its plus side is VCC, 3.3 V on our board. Its minus
  side is GND (ground), the point that the board calls 0 V. Current flows only around a closed loop:
  out of the plus side, through the chip and back to GND.
- A resistor holds back the current. Its size is its resistance, in ohms (Ω). A path from VCC to GND
  that holds back almost no current is a short circuit: a large current can flow through it and
  damage the board.
- An oscilloscope (scope for short) draws a voltage against time. One recording is a capture, and
  the line it draws is a trace: a power trace when it follows a chip's current. We also count
  captures as traces: 300 traces are 300 captures.
- A probe joins the board to an input of the oscilloscope. Its tip, with a small hook that grips,
  goes on the point you measure. Its ground clip, at the end of a wire on the probe's side, goes on
  GND. The oscilloscope measures the voltage between the two.
- Noise is a small random wiggle, up and down, that every circuit adds to a voltage. The wires also
  pick up radio, which adds more. So no two captures of the same thing are exactly the same.
- A key is a secret number that sets how a message is scrambled. Whoever has the key can read the
  message.

<details>
<summary>Units: mV, µs, ns, kHz, MHz, MΩ, pF</summary>

The letter before a unit says how many:

| Letter | Means | For example |
|---|---|---|
| G | a thousand million | 3 GHz, the fastest wave our amplifier is sold for |
| M | a million | 8 MHz, our chip's clock, and about 100 MHz, FM radio |
| k | a thousand | 100 kHz, an LED blinking so fast that it looks lit all the time |
| m | a thousandth | 100 mV, about what our chip's trace swings, a fifteenth of a 1.5 V battery |
| µ, or u in programs | a millionth | 28 µs, one capture of the SPA: 35,000 of them would fit in a second |
| n | a thousandth of a µ | 2 ns between two samples: light goes 60 cm in that time |
| p | a thousandth of an n | 22 pF, ten million times smaller than the board's 220 µF capacitors |

Capital M and small m are far apart: 1 MΩ is a million ohms, and 1 mΩ a thousandth of one ohm. On a
schematic or a board, 3V3 is 3.3 V, 51R is 51 Ω and 1u is 1 µF.

A frequency counts how many times a second something repeats, in hertz (Hz). The faster it repeats,
the less time each repeat takes:

```
time of one repeat in ns = 1,000 / frequency in MHz
```

At 8 MHz, one tick of our chip's clock lasts 1,000 / 8 = 125 ns.

</details>

<details>
<summary>The chip and its board: clock, pin, flash, reset, data sheet, schematic, shunt, capacitor, header, jumper, test point, USB-serial adapter</summary>

- The clock is a signal that ticks at an even pace, and the chip takes one small step at each tick.
- A pin is one of the chip's metal legs. It is high when the chip puts its supply's voltage on it,
  and low at 0 V.
- Flash is the memory that keeps the firmware when the power is off.
- A chip held in reset runs nothing. When the reset ends, its program starts from the beginning.
- A data sheet is the document where a part's maker says how it works and what its limits are.
- A schematic is a map of a circuit, with a symbol for each part and a line for each connection. The
  board has the same names printed on it: R1 is a resistor, JP2 a header, T.VCC a test point.
- The shunt is the resistor in the wire that feeds the chip, R1 on our board. It turns the chip's
  current into a voltage.
- A capacitor stores a little electric charge. Its size is in farads (F).
- A header is a group of metal pins on a board, in one or more rows. A jumper is a small plastic cap
  that joins two of them: closing it means putting it on, and opening it means taking it off. Jumper
  wires are short wires with a socket at each end, which fit on such pins.
- A test point is a hole in the board where you solder a loop for a probe's hook to hold.
- A USB-serial adapter lets the PC talk to the chip through a serial port, one bit after another:
  its TX pin sends and its RX pin receives.

</details>

<details> <summary>The oscilloscope and what it shows: sample, division, channel, trigger, 10X,
amplifier, DC, AC, peak to peak, filter, bandwidth limit, coax, SMA, BNC, terminator, dB,
multimeter</summary>

- A sample is one measurement of the voltage. 500 MSa/s means 500 million samples a second, one
  every 2 ns.
- A division is one square of the screen's grid: at 0.2 V per division it is 0.2 V tall, and at 2 µs
  per division it is 2 µs wide.
- A channel is an input whose voltage the oscilloscope draws. The chip's signal goes into channel 1.
- The trigger is the signal that tells the oscilloscope when to record. Ours comes from a pin of the
  chip, which goes high just before the chip works on the secret.
- 10X and 1X are the two positions of our probes' switch. At 10X the probe divides the voltage by
  10, and the oscilloscope, once told so, shows the voltage at the tip again. At 1X it divides
  nothing, but it weakens fast changes, and the chip's are fast, so we measure the chip at 10X. An
  amplifier is a circuit that makes a voltage bigger. A passive probe, like ours, has none inside.
- DC is the steady part of a voltage or a current, and AC the part that changes.
- Peak to peak is the distance from the lowest to the highest point of a trace.
- One voltage can hold slow and fast changes at the same time, as a sound can hold a low note and a
  high one. A filter weakens some and lets the others through: a high-pass filter weakens the slow
  ones, and a low-pass filter the fast ones. The oscilloscope has a low-pass filter of its own, its
  bandwidth limit, which weakens what is faster than a set frequency, such as 20 MHz.
- A coax cable is a wire inside a round shield. SMA (small, it screws on) and BNC (on each input of
  the oscilloscope) are round connectors for it.
- A 50 Ω terminator is a small plug that puts 50 Ω across an input. Our pickup needs one, and a
  passive probe does not.
- Decibels (dB) say how many times bigger one voltage is than another: 6 dB is about 2 times and
  20 dB is 10 times. When decibels add up, the times multiply: 26 dB is 20 + 6, so about 10 × 2 = 20
  times.
- A multimeter measures the voltage between its two leads or, on its ohms range, the resistance
  between them. The black lead goes in the socket marked COM and the red one in the socket marked V,
  never in the one for amperes (A): there the meter is almost a plain wire. To check a supply, turn
  the dial to DC volts. To check a joint, unplug the board first, then turn the dial to ohms.

</details>

<details>
<summary>The secret and the attack: AES, plaintext, ciphertext, leak, candidate, bit, byte, hexadecimal</summary>

- To encrypt is to scramble a message, the plaintext, with a key. The result is the ciphertext. AES
  is the standard way to encrypt that our second lesson attacks.
- A chip leaks when something you can measure, here its current, changes with a secret.
- A candidate, or a guess, is a value that the attack tries for one piece of the secret.
- A bit is a 0 or a 1. A byte is 8 bits, and each bit doubles the number of values: 2 × 2 × 2 × 2 ×
  2 × 2 × 2 × 2 = 256, from 0 to 255.
- Hexadecimal writes a byte with two digits of 4 bits each: 0 to 9, then a to f (or A to F) for 10
  to 15. 0x marks a number written that way: 0x64 is 6 × 16 + 4 = 100.

</details>

<details>
<summary>Numbers that sum up many numbers: average, median, rms, standard deviation, sigma, M, correlation</summary>

Four of our runs of spa.py, the program of the first lesson, took 425, 581, 963 and 579 captures.

- The average, or mean, is their sum divided by how many there are: 2,548 / 4 = 637.
- The median is the one in the middle once they are sorted: 425, 579, 581, 963. With an even count
  it is halfway between the two in the middle, here 580. The slow run, 963, pulls the average up and
  leaves the median where it is.
- The standard deviation tells how far numbers usually lie from their average. The numbers 8, 10 and
  12 have the average 10 and a standard deviation of 2. The numbers 0, 10 and 20 have the same
  average and a standard deviation of 10.
- Sigma counts how many standard deviations a number lies above the average, or below it when there
  is a minus sign. Next to 8, 10 and 12, the number 26 stands at (26 - 10) / 2 = 8 sigma.
- The rms is a kind of average size of a wiggle that goes above and below zero.
- M is how many captures spa.py averages for each attempt. M = 1 is the least.
- The correlation, r, tells how well two lists of numbers move together: 1 when they go up and down
  exactly in step, -1 when one goes up exactly as the other goes down, and near 0 when they have
  nothing to do with each other.

</details>

## How it works

### Side channels

A chip that checks a password replies OK or FAIL. One that encrypts data scrambles a message with a
secret key, a number that sets the scrambling, and replies with the scrambled message, the
ciphertext: whoever has the key can unscramble every message. While a chip works, it also gives away
things nobody meant it to: how long it takes, how much current it draws, the radio waves it sends
out. Each of these is a side channel, and an attack that reads a secret through one is a
side-channel attack; the field is called side-channel analysis, SCA for short. Paul Kocher's 1996
paper showed that the time an operation takes can give a key away [5]. His 1999 paper with Joshua
Jaffe and Benjamin Jun showed that the power a chip uses can too [6]: that is power analysis. Our
chip's supply stays near 3.3 V, so the power it uses rises and falls with its current, and we
measure the current. Simple Power Analysis (SPA) reads the secret from the shape of the power
traces, as the SPA lesson does. Differential Power Analysis (DPA) [6] and Correlation Power Analysis
(CPA) [7] find it with statistics over many captures, as the CPA lesson does.

### Why the current follows the work

A microcontroller works in tiny steps, one at each tick of its clock, and ours ticks 8 million times
a second (8 MHz). The ATmega328P is a CMOS chip [8]: it is built from transistors, tiny switches
that turn on and off. Each time one switches, a little electric charge moves, and the current the
chip takes from its supply changes with it [9]. At every tick many switches move at once, so the
current comes in short bursts. Different work moves different switches. An addition, for example,
may use other circuits than the copy of a value into a register (a tiny memory inside the chip), so
the two can draw different currents [9]. The data counts too.

So the current shows what the chip does and the data it works on. The SPA lesson uses the first:
look at how long the chip works. The CPA lesson uses the second: look at how much current it takes.
When the chip takes more current, the trace goes down: "The shunt turns the current into a voltage"
says why.

In the SPA lesson the password check stops at the first wrong character, and the current shows when
it stops. We try each character in turn, and keep the one that keeps the chip busy longest. The
first picture of this page has one line for each right character. The black mark on each line shows
where that character makes the chip's work differ, and each mark stands farther to the right than
the one above it.

In the CPA lesson the chip mixes each byte of a message with a byte of the key, and its current
follows how many bits of the result are 1. The picture in "The power follows the data" shows it: the
more 1 bits, the lower the red line. We send the messages, so we know them, and one byte of the key
can only have 256 values. For each value we work out the result the chip would get for each message,
and count its 1 bits. With the right value, those counts rise and fall with the current from one
capture to the next. With a wrong value they hardly do.

Why does this work, when a long secret cannot be guessed? Our password has 7 characters, each one of
36: a letter from `a` to `z` or a digit. So there are 36 × 36 × 36 × 36 × 36 × 36 × 36 passwords,
about 78,000,000,000. Trying them all would take years. But the chip checks one character at a time,
and its current shows when that one is right: 36 candidates at 7 positions are only 252, and some
repeats on top because of the noise. The key falls the same way, one byte at a time: 256 guesses for
each of its 16 bytes are 4,096, and the PC tries them all on the same captures.

In both lessons you play the attacker. The board is on your table, and you want the secret inside
its chip. You can send the chip passwords and see `OK` or `FAIL`, or send it messages and get them
back encrypted, and you can measure its current. You also know that a password holds only letters
from `a` to `z` and digits, that the check stops at the first wrong character, and that the
encryption is AES, a public standard. You load the password and the key into the chip yourself, so
that you can see whether the attack got them right. Our two programs, spa.py and cpa.py, never use
them.

### From the current to the screen

This is the bench of the lessons: the board, the oscilloscope and the cables between them. Follow
the numbers in the drawing. The USB-serial adapter (1) feeds the board from the PC. The chip's
current flows through a small resistor, R1 (2), which turns it into a voltage. A probe (4) on the
chip's side of R1 takes the changes of that voltage to channel 1 of the oscilloscope (5), and a
second probe (6) tells the oscilloscope when to record. If a word in the drawing is new, go on: the
sections below explain the resistor, the coupling and the trigger, and "The board" explains C1 and
AVCC (3).

![The probe on T.VCC and the trigger probe, drawn](docs/img/setup_probe.png)

### The shunt turns the current into a voltage

An oscilloscope measures voltage, so the current has to become a voltage first. A resistor does
that. The voltage between its two ends is the current through it times its resistance: V = I × R
(Ohm's law), with V in volts, the current I in amperes and the resistance R in ohms. A resistor put
in a wire to measure the current there is called a shunt. Ours is R1, 51 Ω, in the wire that feeds
the chip's VCC pin. Each milliampere through it makes 51 mV: 0.001 A × 51 Ω = 0.051 V. On one of our
boards about 2.5 mA went through it, which makes about 0.13 V.

One end of the shunt is on the supply's side and hardly moves. The other end, the T.VCC test point,
gets what the shunt leaves for the chip. If the supply's side is at 3.300 V, 1 mA leaves 3.249 V at
T.VCC, and 2 mA leave 3.198 V. So more current pulls T.VCC down, and on the screen a burst of
current is a dip. The chip does not use the current up: it goes back to the supply through the
chip's GND pins and the black wire of the drawing above. (The 3.07 V of that drawing is lower
because another resistor of the board, R5, comes before the shunt and takes a share too: "The
shunt's size".)

The supply's end of the shunt hardly moves, so one probe is enough, with its tip on the other end,
T.VCC, and its ground clip on GND. Never put the clip on the shunt: "The oscilloscope's ground" says
why. A larger shunt makes the dips bigger, but it leaves the chip less voltage. Everything between
the shunt and the screen only carries those changes. Water in a pipe gives the same picture, with
the pressure as the voltage:

![A shunt and Ohm's law, next to water in a narrow pipe](docs/img/concept_shunt.png)

### The capacitor

A capacitor is two metal plates with an insulator between them, so no current can cross it. When
the voltage across it changes, charge piles up on one plate and leaves the other, and while that
happens a current flows in the wires on both sides. When the voltage stops changing, the current
stops. So a capacitor in series (in the same wire as something else, one after the other) lets
changes through and blocks a current that stays steady, called DC (direct current). A stretchy wall
across a water pipe does the same:

![A capacitor as a stretchy wall in a water pipe](docs/img/concept_capacitor.png)

In a signal's path, a capacitor passes the changes and stops the steady part. The oscilloscope's AC
coupling (AC means alternating current, the part that changes), which the lessons use with the 10X
probe, is a capacitor in its input:

![What a capacitor in series lets through](docs/img/concept_ac.png)

A capacitor's size, its capacitance, is in farads: 1 µF is a thousand nF, and 1 nF is a thousand pF.
On our benches, capacitors also do these jobs:

- An optional 100 nF from the USB-serial adapter's DTR pin, which the PC can switch, to the chip's
  RESET pin, which restarts the chip, passes only DTR's change: when the PC turns DTR on, RESET gets
  a short pulse, and the chip restarts once. The adapter of the lessons goes to RESET with no
  capacitor, and "The serial adapter" says what that changes.
- The two next to the crystal, the part that sets the speed of the chip's clock, let it run: the
  chip's data sheet recommends two equal ones of 12 pF to 22 pF [8].

### The oscilloscope and the trigger

While it waits for the signal at its trigger input, EXT, to rise, an oscilloscope samples all the
time; then it keeps only a stretch of time around that moment, some of it from before. "The trigger"
shows the pulse our firmware puts on pin PC0 for this, and a probe joins that pin to EXT. A chip in
a real product gives no such pulse; ours does, to keep the lessons simple. The PC sets the
oscilloscope up and reads each capture over USB or the LAN (a local network). It also talks to the
chip through the USB-serial adapter: spa.py sends password attempts, cpa.py sends messages to
encrypt, and both read the chip's answers. They are the programs of the two lessons.

### The oscilloscope records a window of voltages

The oscilloscope records each sample as a whole number, a code, and its codes cover only a window of
voltages: the volts per division sets how tall the window is, and the offset where it sits (a
positive offset moves the window down and the trace up on the screen). On our SDS1202X-E the window
is about 10 divisions tall [10], a little taller than the screen's 8 divisions [11], so a trace that
stays on the screen is inside it. A sample past the window gets the code at its edge, so a trace
that goes past it comes out clipped, flat where its peaks were, and those peaks are lost; the flat
parts sit past the screen's edges, out of sight. spa.py and cpa.py move the offset so that the
signal sits in the middle of the window, and print it: at the 0.1 V a division of the lessons' 10X
probe, `auto offset: +0.02 V, the window -0.520 to +0.476 V` in "Run the SPA yourself". They warn
when samples clip or come close to the window's edges, and "Run the SPA yourself" says what to do
about it. A larger volts per division makes the window taller, but go up one step at a time: a
larger scale also records more of the oscilloscope's own noise ("A bigger shunt: more signal, and
more noise").

![A trace inside the oscilloscope's window, and one past it, clipped](docs/img/concept_window.png)

## The oscilloscope's ground

A probe shows the voltage at its tip against its ground clip (the clip at the end of its ground
lead, the wire at its side). On the board, every ground clip goes on GND. A ground clip on any other
point can join that point to GND through the oscilloscope: a short circuit.

### Every ground clip is the same wire

Each input of the oscilloscope (channel 1, channel 2 and EXT) is a BNC socket: a contact in the
middle for the signal, and a metal ring around it. Inside, a metal frame joins every ring. The mains
cable, the cable to the wall socket, has an earth wire that joins that frame to the socket's earth
contact, and through the building's wiring to earth [11]. On a probe, every metal part you can
touch, except its tip and the pin inside its plug, is joined to the ring of its plug, its ground
clip too [12]. So on ours every ground clip is the same wire, the oscilloscope's ground, whatever
input its probe is in, and so is the shield of every coax cable on an input. Most oscilloscopes are
built this way; those made to float away from earth say so in their manual [12].

The board's GND is a different wire until something joins the two. On the bench of the lessons, both
probes' ground clips and the USB cables do: the clips sit on the board's GND, and the oscilloscope
and the serial adapter, which powers the board, both go to the PC by USB.

![Every ground clip is the same wire](docs/img/ground_one_wire.png)

### A ground clip on anything but GND makes a short circuit

Two ground clips on two points at different voltages join those points through the oscilloscope, and
a current flows through it [13]. That is a short circuit: a path that holds back almost no current,
so a large current can flow, and it can damage the board or the probe [13].

One clip alone makes the same short when the board's GND already reaches the oscilloscope's ground,
as it does on our bench. So never put one probe across the shunt, its tip on one end and its clip on
the other. Both ends sit near the supply's 3.3 V, and the clip would join either of them to GND
through the oscilloscope. Keep to the rule even where nothing seems to join the two grounds: the
earth wires of a desktop PC and of the oscilloscope can join them, and so can one more cable or
probe. A multimeter on its own battery, set to DC volts with its red lead in the socket marked V,
and with no other cable, is joined to nothing else, and on volts its leads let almost no current
through, so its two leads can go across the shunt, as "Check the supply and the clock" asks in the
part on 16 MHz.

![A ground clip on the shunt makes a short circuit](docs/img/ground_short.png)

### Never cut the earth off

Some people cut the oscilloscope's earth off, so that its ground no longer joins earth and its clip
can go anywhere [12]. Do not do it. The oscilloscope's ground, with every ring, every metal part and
every ground clip, then takes the voltage of whatever the clip touches, measured against earth. On a
circuit fed from the mains, that can be hundreds of volts [12]: if you touch that metal while you
touch anything joined to earth, such as another instrument's metal, a current goes through you, "a
dangerous or deadly shock hazard" [12]. With the earth cut off, the oscilloscope's USB cable still
joins its ground to the PC's: a laptop on its battery then takes the clip's voltage too, on its
metal and its ports, and a desktop PC with an earthed plug, joined to earth by its mains cable,
joins the clip's point to earth through the USB cable, a short circuit. Plug the oscilloscope into a
socket with an earth contact, as its manual asks [11]. A power strip or plug adapter with no earth
contact cuts the earth off as a cut wire does [11]. Most earthed plugs carry the earth as a third
pin or as metal strips on their sides, but a contact you can see does not prove that the socket's
earth is wired. A simple plug-in socket tester can show a missing earth, but it can also pass a bad
one: have an electrician check a socket you are not sure of.

![With no earth, the oscilloscope's metal takes the clip's voltage](docs/img/ground_no_earth.png)

### Across the shunt with two probes and Math

With two probes you can see the voltage across the shunt: both clips on GND, one tip on each end,
and the oscilloscope's Math function subtracts channel 2 from channel 1, point by point [11]. That
works for slow signals far above the noise [12], but the chip's changes are fast and small.

A movement shared by both ends of the shunt is the common mode, such as the supply moving each time
an LED on it blinks ("Noise on purpose: the LED"). Math takes it out only as far as the two probes
and the two channels match: if channel 1 reads 1 % higher than channel 2, 1 % of the common mode
stays. They never match exactly, in gain or in delay, and the faster the common mode changes, the
more of it stays [12].

The lessons measure with one probe, on the chip's end of R1 against GND, on a board whose capacitors
keep R1's supply end nearly still ("The board"). Our pickup and a differential probe, later, read
across the shunt with no ground clip on it ("A differential probe, and the pickup").

![Across the shunt with two probes and Math](docs/img/ground_math.png)

### Good habits

- Plug the probe into the oscilloscope first, then clip its ground on GND (on the Notduino, the GND
  test point next to the RST button, as "The probes" shows), then put its tip on the point. Take it
  off the other way round: the tip first, then the ground clip, then the plug [12].
- As far as you can, move probes and clips with the board off [13], and wires, jumpers and parts
  too: unplug what powers it, the serial adapter or the USBasp, from the PC first. Never solder on a
  board that has power: unplug it and take the probes off it.
- Never leave a ground clip hanging loose: it is the oscilloscope's ground, and it can swing onto a
  pin [12]. Keep a probe you do not use away from the board.
- Static electricity from your body can damage the oscilloscope [11] and a probe with an amplifier
  in it [12]: before you pick up a board or connect a cable, touch the metal ring of one of the
  oscilloscope's inputs, which is joined to earth.
- Tape the probes' cables and any coax cable to the table, or weigh them down, and leave each ground
  lead as the setup asks. A probe's cable that hangs off the table can catch on your clothes and
  pull the board and the oscilloscope off it [13], and so can a coax cable. A probe that moves can
  also slip off its test point, as "The probes" shows.
- Never probe inside anything that plugs into a wall socket, such as a phone charger: parts of it
  can sit hundreds of volts away from earth [12], and a ground clip there shorts them to earth
  through the oscilloscope.

## With only an oscilloscope

To measure, the lessons need a Notduino built from NewAE's kit with its 51 Ω shunt, an oscilloscope,
a 10X probe on channel 1 and a second probe for the trigger. The first probe goes on the T.VCC test
point, the chip's end of R1. NewAE's guide takes the same signal from the board's SMA connector [1],
and "Less noise: a ground spring or a coax cable" tries that way later.

First get the parts of "You need". Then you set the bench up once, in the steps of this table, and
both lessons run on it. The table has names that you do not know yet: the section of each step
explains them. Go on to the next step when you see what the last column says. If you do not see it,
its section says what to check. You can stop after any step and go on another day: the chip keeps
its settings and its firmware with the power off. In a new PowerShell window, type again the `cd`
line of "Get the code" and the `$env:PATH` line of "What to install".

| Step | Where it is explained | What powers the board | It went well when |
|---|---|---|---|
| 1 | "Build the board" | Nothing | On the multimeter's ohms range, the reading between JP4's pins 1 and 2 climbs past 102 Ω. After that check, the chip goes into its socket |
| 2 | "What to install", "Get the code", "Install the Python packages" | Nothing | pip ends with `Successfully installed` |
| 3 | "A new chip", once for each new chip | The USBasp, with nothing on JP4 | avrdude prints `502 bytes of flash verified` |
| 4 | "The serial adapter" | From here on, the serial adapter at 3.3 V, with the USBasp off the board | Before they go on the board, the adapter's VCC and TXD wires each read about 3.3 V against its GND wire. With all five wires on and the adapter plugged in again, the board's red LED, marked PWR, lights |
| 5 | "Load the firmware" | The serial adapter | avrdude prints `454 bytes of flash verified` |
| 6 | "Check the chip" | The serial adapter | The chip answers `OK` to `dr3gcl4` and `FAIL` to another password |
| 7 | "Let Python reach the oscilloscope" | It does not matter | findscope.py ends with a line that starts with `scope:` |
| 8 | "The probes" | Nothing while you put the probes on, then the serial adapter | T.VCC reads between 3.0 V and 3.3 V |
| 9 | "Run the SPA yourself" | The serial adapter | spa.py prints `password: dr3gcl4` |
| 10 | "Run the CPA yourself", which first loads another firmware | The serial adapter | cpa.py prints `key as text: dr3gcl4-40c3-key` |

This is the bench of the lessons, ready to run:

![The bench of the lessons, with both probes on and numbers on each point](docs/img/plain_standard_bench.jpg)

1. JP4, with the serial adapter's wires.
2. The 10X probe of channel 1, its hook low on the loop of the T.VCC test point.
3. Both ground clips, on the GND test point next to the RST button.
4. The trigger probe, its hook on the loop of the T.TRIG test point.
5. The pin marked 0 on JP3, another place for the trigger probe.
6. No jumper on JP2, JP8 or JP9.

Our board is the kit as NewAE ships it, plus the parts that "Build the board" adds. The tape at its
bottom edge says 51 Ω, its shunt. The end of an orange wire that goes nowhere lies on the board's
bottom left corner: keep yours off the board. The drawing in "The probes" has the same numbers, and
the steps below it say how to put the probes on.

### You need

For the two lessons you need this list and nothing more, and you can leave out what it calls
optional. The oscilloscope is the expensive part of it. Buy the parts of our pickup later ("What the
pickup needs"), and start without its amplifier, a small board that makes the signal bigger: in our
tests it made no attack faster ("What to buy first").

- A Notduino built from NewAE's CW304 kit [1] as NewAE ships it, with all its capacitors and its
  51 Ω shunt at R1. NewAE lists the kit as discontinued [1]. If you cannot find one, you can have
  the bare board made. A PCB maker is a company that makes boards from a set of files called
  Gerbers. Open `NPCB-CWTARG-NOTDUINO-02.zip` in NewAE's design files
  (https://github.com/newaetech/chipwhisperer-target-misc/tree/main/cw304_notduino/gerbers), save it
  with GitHub's Download raw file button, and upload it, as it is, to the maker's order page. Fill
  in the form with the values of its README.txt: 7.2 cm x 5.8 cm, material FR4, 1.6 mm thick, finish
  HASL. The board has two copper layers. If the maker asks, the file that ends in `.MILL.GML` is the
  board's outline, and the one that ends in `.NCDRILL.DRD` has its holes. Any color will do: ours is
  purple. Then buy the parts that NewAE's guide lists under "Kit Parts" [1]. The chip there is the
  ATmega328P-PU, the long one with 28 legs. Buy the narrow 28-pin socket, whose two rows are 7.62 mm
  (0.3 inch) apart. The 220 µF capacitors go on printed circles 6.5 mm wide, with their holes 2.54
  mm apart. Buy 16 V ones, as ours are: the board gets up to 5 V. The list asks for a 2x4 pin
  header, but its place, JP8 and JP9, has four holes in all: a 2x2 one fits, and the lessons use
  neither.
- An Arduino UNO R3 has the same chip, but no shunt in the chip's supply, so the lessons do not run
  on it as it comes. "An Arduino UNO clone with the ATmega328P in TQFP-32" says how to add a shunt
  to a clone whose chip is the small square one: you lift two of its pins. We have not run spa.py
  and cpa.py on an UNO yet.
- The Siglent SDS1202X-E oscilloscope [10]: spa.py and cpa.py drive this model and no other, over
  USB or the LAN. We have tried it on firmware 1.3.28 only. Siglent's data sheet, linked from the
  page of [10], lists two passive probes and a USB cable as its standard accessories: one probe is
  for channel 1, at 10X, and the other for the trigger input, EXT. The four-channel SDS1104X-E and
  SDS1204X-E have no EXT input [11], so the two programs do not run on them as they are.
- If you have another oscilloscope, somebody who writes Python has to write its driver first, the
  file that sets it up and reads its captures:
  [rfsnitch/scopes/template.py](rfsnitch/scopes/template.py) says what it needs. That oscilloscope
  has to take commands from a PC over USB or the LAN, and our programs use its EXT input for the
  trigger. Every attack in this README ran on our SDS1202X-E, at 500 MSa/s for spa.py and 250 MSa/s
  for cpa.py, 8 bits a sample. With no driver you can still read both lessons: their figures show
  our own captures.

The other parts and tools:

| What | How many | What to look for |
|---|---|---|
| 8 MHz crystal | 1 | With wire legs, which shops call through-hole. The flat parts with no legs, called SMD, do not fit this board. The kit has none |
| 22 pF ceramic capacitor | 2 | With wire legs too. The kit has none |
| Six-pin shrouded header, for JP6 | 1 | Two rows of three pins, 2.54 mm apart, with a plastic box around them. A cut in one side of the box, the notch, takes a small bump of the plug, its key, so the plug goes in only one way. The kit has none [1] |
| USBasp [14], with an adapter from its 10-pin cable to a 6-pin plug | 1 | A programmer, a small USB device that writes into a chip. A new chip cannot take our firmware through the serial adapter until the USBasp has written a small program into it, once ("A new chip") |
| USB-serial adapter | 1 | Ours is a DSD TECH SH-U09C5, and the photos of "The serial adapter" fit it. Another one needs a DTR pin, a supply pin that gives 3.3 V, which powers the board, and a TXD pin at 3.3 V too |
| USB cable | 1, for the oscilloscope: it comes with the SDS1202X-E | Our serial adapter has its own USB plug and needs no cable. Look at yours, and at your USBasp |
| Jumper wires | A few | With a socket at each end, which shops call female to female. One joins the adapter's DTR pin to the board. An adapter that comes with no cable needs four more |
| Multimeter | 1 | With DC volts and ohms |
| Soldering iron with its stand and sponge, solder, side cutters, tweezers, desoldering braid, safety glasses | 1 of each | The stand holds the hot iron each time you let go of it. The sponge, wet, cleans its tip. The solder is a thin wire for electronics, which shops call rosin core. The side cutters trim the legs. The braid takes solder off, and the tweezers pull out the leg of a part while the iron melts its solder |
| Plastic screwdriver | 1 | A small one, for the screw that adjusts the probe ("The probes"). Look in the probe's bag first: Siglent's PP215, our probe, comes with a tool for that screw |
| Tape | 1 roll | To hold the cables on the table, and some parts on the board while you solder them |
| USB ports on the PC | 2, free at the same time | For the serial adapter and the oscilloscope. The plug of our adapter is the large flat one, USB-A: a laptop that has only the small USB-C ports needs a USB hub with the large ones |
| Optional: a soldering practice kit | 1 | A small board with parts to solder, to practice on if you have never soldered. An old circuit board works too, but not one from a camera or from anything that plugs into a wall socket: its capacitors can hold a dangerous charge |
| Optional: the probe's ground spring, which Siglent's PP215 comes with, or a coax cable from SMA male to BNC male and one of the kit's two jumpers | 1 | For less noise, after the lessons ("Less noise: a ground spring or a coax cable") |

If the serial adapter has a switch or a jumper for 3.3 V and 5 V, set it to 3.3 V before you wire
it. The voltage on a pin of the chip must never be higher than the chip's supply plus 0.5 V [8]. On
some adapters that jumper changes only the supply pin, and TXD stays at 5 V, too much for the chip:
do not use one of those. "The serial adapter" says how to check yours with the multimeter.

You also install these programs ("What to install"): Git (https://git-scm.com/), Python 3.11 to 3.15
(https://www.python.org/downloads/, we use 3.14), avrdude [15] and, on Windows, Zadig [16]. To build
the firmware yourself, avr-gcc 8 or newer and AVR-LibC [17].

We run the code on Windows 11. It is written for Linux and macOS too, but the only part we have run
there is cpa.py on saved captures, on Ubuntu. On Windows, type the commands below in PowerShell: Git
Bash drops the backslashes of `venv\Scripts\python`. To open PowerShell, type PowerShell in the
Start menu and press Enter. After you install a program, open a new window: one that was already
open may not find it. In PowerShell, `cd` followed by a folder's name goes into that folder, and
`cd ..` goes back out.

### The board

![The Notduino's schematic](stuff/cw304_schematic.png)

This is the kit's schematic, by NewAE [1]; a copy is in [stuff/](stuff/), under the Apache License
2.0. Points that carry the same name, such as VTARG, are joined. VTARG is the board's supply, which
JP6 calls VTG, and the schematic's TIO1 and TIO2 on JP4 are the pins printed RXD and TXD on the
board. The schematic names the chip's family; the kit's chip is an ATmega328P, which shares its data
sheet with the others [8]. Follow the supply from JP4 pin 2, where the serial adapter feeds it, to
the chip:

1. C7, a 220 µF electrolytic capacitor [1], and C5 sit at the input, with the T.+3.3V test point.
2. R5, 51 Ω, comes next.
3. After R5 sit C6, the other 220 µF electrolytic, and the small ceramic capacitors C4, C3, C2 and
   C1. C1 is at AVCC, which powers the chip's analog parts and its pins PC0 to PC3 [8], the
   trigger pin among them; the board takes AVCC from this side of R1.
4. Then come R1, the shunt, drawn just above JP2, and the chip's VCC pin, pin 7, with the T.VCC test
   point. Between R1 and the chip there is no capacitor at all.

Most of our drawings leave out R5, C2 to C7 and T.+3.3V for simplicity, but the kit has them all:

![The board's supply from JP4 to the chip, drawn](docs/img/setup_supply.png)

An electrolytic capacitor stores much more charge than a small ceramic one. Its two legs are not
the same: the one marked "−" goes to GND. Large capacitors on a supply, like C6 and C7, are called
bulk capacitors.

R5 and C6 make a filter. C6 needs a lot of charge to change its voltage, and R5 lets only a small
current through to bring it, so a fast wiggle of the supply is over before C6's voltage can follow
it. With 51 Ω and 220 µF the filter starts to weaken changes from about 14 Hz on,
1 / (2π × 51 Ω × 220 µF), where π is about 3.14, and the faster a change, the less of it gets
through.

The capacitors after R5 are there for the chip. Each time the current into its VCC pin jumps, they
give it the extra current through R1, and R5 tops them up slowly. So every jump of that current
goes through R1 and shows at T.VCC, smoothed: its fastest part comes first from a little charge the
chip holds, like a small capacitor ("A bigger shunt: more signal, and more noise"). A capacitor
between R1 and the chip would supply the jumps itself, and they would not go through R1: the shunt
would see only their average. That is why all the capacitors are on the supply's side of the shunt
and none on the chip's side. The current into AVCC, the trigger pin's included, comes from R1's
supply end and does not go through R1.

A probe that measures against GND has a drawback: it also sees any movement of the whole supply, the
common mode of "Across the shunt with two probes and Math". Here the capacitors keep R1's supply
end nearly still, so what moves T.VCC is mostly the chip; "Along the supply" shows it on our board.

### The shunt's size

The kit's shunt is 51 Ω: each milliampere through it makes 51 mV across it, and more current pulls
T.VCC down. With no amplifier, the probe needs all the signal it can get, so the larger shunt suits
this setup.

That voltage comes out of the chip's supply. Our serial adapter is set to 3.3 V, and T.VCC read
3.07 V on a multimeter (3.08 V on the oscilloscope in DC): R5 and R1 take the rest, and each jump of
the chip's current pulls T.VCC down a little more, for a moment. The data sheet lets the chip run at
up to 4 MHz from 1.8 V, 10 MHz from 2.7 V and 20 MHz from 4.5 V. In between, the voltage it needs
rises evenly, so at 8 MHz it needs 2.4 V [8]. The fuses, settings that "A new chip" writes into the
chip, also make it reset itself when its supply falls below a level between 2.5 V and 2.9 V, which
depends on the chip [8]. A larger shunt, or more current through R5, brings T.VCC closer to those
limits: an LED on one of the chip's pins, or a faster clock, which takes more current and needs more
voltage, 3.8 V at 16 MHz by the same reckoning. Below them, the chip resets, or runs where its data
sheet promises nothing. A smaller shunt leaves the chip more of its supply: our pickup, which does
not divide the signal by 10 as the probe does, did well on 10 Ω with its amplifier and without it
("The pickup with no amplifier"). "The probes" says how to check T.VCC.

Keep the kit's 51 Ω for the lessons. Through the 10X probe, on another of our boards, spa.py mostly
needed fewer captures with it than with 10 Ω ("More captures through the 10X probe").

### Build the board

Open NewAE's guide next to this page, at its part ["Kit
Assembly"](https://chipwhisperer.readthedocs.io/en/latest/Targets/CW304%20Notduino%20Target.html#kit-assembly)
[1]. It has a photo of the parts with their names, and a video of the work. The first photo of that
page, at its top, shows the finished board from above: copy from it where each part goes. It does
not show the flat edge of the LEDs or the marked leg of C6 and C7 well: the text below says which
way round they go. In the photo all the resistors look alike: the bare board has the value of each
one printed at its place (51R, 10k or 330R), and NewAE's guide gives the colored bands of each value
under "Kit Parts". Your board will differ in three things. It has no jumper on JP2 or JP8, it has
metal loops in T.VCC and T.TRIG, and it has the parts that the kit lacks, at Q1, C8, C9 and JP6.

If you have never soldered, read ["Soldering is
Easy"](https://mightyohm.com/files/soldercomic/FullSolderComic_EN.pdf) first, a free comic of eight
pages. Then practice on something cheap, with the rules and the steps below.

Put your safety glasses on before you start: solder can spit, and a leg flies off when you cut it.
The iron's tip burns at a touch: hold the iron by its handle, put it back in its stand each time you
let go of it, and unplug it when you finish. Work where the air moves, and keep the iron away from
isopropyl alcohol and anything else that burns. Wash your hands when you finish: some solder has
lead in it, which is poisonous.

Each joint goes like this:

1. Push the part's legs through their holes, from the side of the board where the parts' names are
   printed, until the part sits flat. Bend long legs apart a little, so that the part does not fall
   out, and turn the board over.
2. Clean the iron's tip on a wet sponge. Touch the leg and the pad, the ring of metal around its
   hole, with the tip at the same time, for about a second.
3. Feed 1 mm to 3 mm of solder under the tip. Take the solder away, and a second later the iron.
4. Cut the leg just above the solder, and hold it while you cut. Legs that are already short, such
   as those of the socket, stay as they are. Keep three of the cut legs: you will need them for the
   test points.

A good joint covers the whole pad and surrounds the leg, in a small bump. If you can still see part
of the pad or of the hole, heat it again and add a little solder. If the solder reaches another pad,
lay the end of the desoldering braid on it and press the iron's tip on the braid. Hold the braid by
the reel it comes on: the copper gets very hot. When the braid has soaked up the solder, lift the
braid and the iron together, or the braid sticks to the pad.

Solder the lowest parts first [1]: the resistors, then the 28-pin socket, then the rest, the tallest
last. A tall part keeps the board off the table, and a low one can then drop out of its holes. The
legs of the socket and of the headers are too short to bend: hold each one in with a piece of tape
while you turn the board over. The socket goes with its notch on the notch printed at one end of
IC1's outline, and the chip stays out of it for now. The kit's five 100 nF ceramic capacitors fill
C1 to C5, although the schematic marks C3 to C5 as 1u. Some parts go in one way round only [1]:

- The flat edge of each LED goes on the flat mark printed on the board.
- C6 and C7 have their negative leg marked on their side. It goes in the hole with the "−" mark, a
  short bar printed by one of the two holes, so that the negative legs of the two face each other.
- The 20-pin shrouded header goes with its notch on the mark printed on the board.

Also solder what the kit lacks: an 8 MHz crystal at Q1 and two 22 pF capacitors at C8 and C9, parts
with wire legs (through-hole), as in the photos, and the six-pin shrouded header at JP6. Solder that
header with its notch toward the USR button, S1, as on ours in the photo below: the six-pin plug of
our USBasp's adapter has a key that fits the notch, so it goes in only one way. If your plug has no
key, turn it so that the mark of its pin 1 is on the side of the notch. With plain pins at JP6 the
plug fits either way round, which is why "You need" asks for the shrouded header.

Then solder loops into three test points, for the probes' hooks and clips to hold: T.VCC, T.TRIG and
the GND point next to the RST button. NewAE's guide says the test points "can be made using a
cut-off resistor lead" [1]. Bend the leg into a small loop that stands up from the board, with room
under it for the probe's hook, and solder it into the hole, both its ends if they fit. The GND point
has two holes, one for each end of the wire. At T.VCC and T.TRIG ours are ready-made test points, a
metal loop on a white plastic base, and at that GND point a loop of bare wire, as the photo below
shows. Our board also has loops at T.+3.3V and at a second GND point, next to X1, which the lessons
do not use.

Put no jumper on JP2, JP8 or JP9. NewAE's guide says to remove the jumpers of JP8 and JP9 when a
crystal is fitted [1], and the probe needs none on JP2. One jumper must never go on while you
measure, the one across the two pins of JP2's row next to R1: it shorts R1, and NewAE shows it only
for clock glitching, with no power measurement [1]. Later, the coax cable of "Less noise: a ground
spring or a coax cable" needs a jumper on JP2's pins 2 and 4.

![The shrouded header on JP6](docs/img/plain_icsp.jpg)

The shrouded header on JP6, its notch toward the USR button, and the loops of T.TRIG and T.VCC on
their white bases and of the GND point next to RST.

X1 and X2, the two SMA connectors, have no holes: slide each one onto the edge of the board, its
middle leg on the side with the parts' names, and solder its legs to the pads on both sides. The
lessons do not use them. Both carry the same signal: their centers are joined, and JP2's middle row
goes to both. What each position of JP2 does, and what JP8 and JP9 do:

![JP2's positions and the two SMA connectors, drawn](docs/img/setup_jp2.png)

![JP8, JP9 and the crystal, drawn](docs/img/setup_clock.png)

Later, on other boards of ours, we swap some of these parts: the shunt at R1, the crystal at Q1,
and what sits at C3 and C6. Pin receptacles soldered in those holes let a part plug in and come out
("A second board, with only C1 on its supply"). The lessons need none: solder the kit's parts
straight in.

Check the board before it gets power for the first time, with nothing plugged into it and the chip
still out of its socket.

1. Look at every joint: the solder covers its pad and joins no other. Look at C6 and C7 again too:
   an electrolytic the wrong way round fails, and it can burst.
2. Set the multimeter to ohms: the black lead in the socket marked COM, the red one in the socket
   for volts and ohms, and the 200 Ω range if yours has ranges. Touch the two tips together: close
   to 0 Ω is what a short circuit reads. Hold them apart: what the screen shows now means that
   nothing joins them.
3. Put the red lead on JP4's pin 2, marked 3V3, and the black one on pin 1, GND. The two pins are
   neighbors: keep the tips from touching. The reading can start low and climb while the meter's
   small current fills C6 and C7. With no short circuit it climbs past 102 Ω.

If it stays lower, there is a short circuit, and the reading says where to look for solder that
joins two pads:

| It stays close to | The short circuit is | Look at |
|---|---|---|
| 0 Ω | Before R5 | JP4's pins 1 and 2, C5, C7, and pins 17 and 18 of the 20-pin header |
| 51 Ω, R5 | Between R5 and R1 | C1, C2, C3, C4, C6, and pins 20 to 22 of the socket |
| 102 Ω, R5 and R1 | After R1 | T.VCC, and pins 7 and 8 of the socket |

Seen from above, with the notch at the top, the socket's pins count from 1 at the top left, down the
left side and up the right one. From below, where the joints are, left and right change places. On
the 20-pin header, pins 17 and 18 are the second pair from the end farther from JP4, level with C5.
Take the solder off with the braid and measure again. Plug nothing in until the short circuit is
gone.

Now put the chip in. The legs of a new chip can stand wider than the socket [8]. If yours do, hold
the chip on its side, with one row of legs flat on the table, and tip its body gently until it
stands upright. Do the same with the other row: both must point straight down. Set the chip on the
socket with its notch at the same end as the printed notch, see that its 28 legs sit in their holes,
and push it down evenly. No leg may fold under it.

The board gets power for the first time in "A new chip", from the USB port's 5 V through the USBasp,
with no protection against a short circuit, as the USBasp's Readme warns [14]. Before that, clear
the cut legs off the table, and from now on keep the board on something that does not conduct, such
as wood or cardboard: its joints stand out below, and a cut leg or a laptop's metal case under it
can join two of them.

### What to install

- Git (https://git-scm.com/), Python 3.11 to 3.15 (https://www.python.org/downloads/, we use 3.14),
  the code and the Python packages, as "Get the code" and "Install the Python packages" say; without
  Git, "Get the code" says how to download the files.
- avrdude 8.1 [15]: on Windows, take `avrdude-v8.1-windows-x86.zip` (it runs on 64-bit Windows too)
  from https://github.com/avrdudes/avrdude/releases/tag/v8.1. The same page has the builds for Linux
  and macOS. Its macOS build is for Intel Macs; on a Mac with an Apple chip, install avrdude from
  Homebrew (https://brew.sh/) instead: `brew install avrdude`.
- On Windows, Zadig [16], for the USB driver of the USBasp ("A new chip" below) and of the
  oscilloscope ("Let Python reach the oscilloscope").
- On Windows, the serial adapter's driver: once you plug the adapter in ("The serial adapter"), it
  should show up under Ports (COM & LPT) in Device Manager (right-click the Start button, then
  Device Manager). If it does not, install the driver from its chip's maker. Ours has an FTDI chip:
  FTDI's VCP driver [18].

avrdude has no installer. On Windows, right-click its zip, choose Extract All, type `C:\avrdude` as
the folder and press Extract. Then open PowerShell and type these two lines:

```
$env:PATH += ";C:\avrdude"
avrdude
```

The first line tells this PowerShell window which folder avrdude is in. The second prints avrdude's
options, and its last line gives the version, 8.1. Each new window needs the first line again before
you use avrdude in it. If PowerShell does not know `avrdude`, type the first line again, and check
with `dir C:\avrdude` that `avrdude.exe` is in that folder itself and in no folder inside it.

On Debian and Ubuntu, `apt` installs avrdude 7.1 or older, too old for the steps below. On Linux,
take `avrdude_v8.1_Linux_64bit.tar.gz` (for an Intel or AMD PC) from the same page and unpack it.
Type the full path of its `bin/avrdude` in place of `avrdude` in every command, those that avrdude
prints too. A normal user can open the USBasp only with a udev rule, a file that tells Linux who may
open a device [14]. `avrdude -c usbasp/u` prints that rule and the commands that install it [15].

### Get the code

Open PowerShell and type these three lines:

```
git clone https://github.com/therealdreg/rfsnitch $HOME/rfsnitch
cd ~/rfsnitch
explorer .
```

The first line downloads our files into a new folder, `rfsnitch`, in your user folder: `C:\Users\`
and your user name, which PowerShell also calls `$HOME` and `~`. The second goes into the new
folder. The third opens it in a window (leave it out on Linux and macOS): you should see
`requirements.txt` and `spa.py`, or `requirements` and `spa` when Windows hides the ends of the
names. This is the `rfsnitch` folder, and every step below starts in it. A new PowerShell window
opens in another folder, so type `cd ~/rfsnitch` in it first. Inside the `rfsnitch` folder there is
one more with the same name, which holds the programs' code: no step below starts there.

Without Git, press the Code button on the GitHub page, then Download ZIP. In your Downloads folder,
right-click the file, choose Extract All and press Extract. Windows puts the folder inside another
one with the same name, so in PowerShell go into both, here and in each new window:

```
cd ~\Downloads\rfsnitch-main\rfsnitch-main
```

That inner `rfsnitch-main` is then your `rfsnitch` folder.

### Install the Python packages

Check Python first: `python --version` must print 3.11 to 3.15. If it prints an older version, or
Windows answers "Python was not found", use `py` in place of `python`: `py --version`, and
`py -m venv venv` as the first line below. Then:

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

### A new chip

Do this section once, with the USBasp [14]. It is a programmer, a small device that writes into a
chip from the PC. It goes on JP6, the board's six-pin ISP header. ISP means in-system programming:
the chip stays on its board. The USBasp writes two things into the chip:

- The bootloader, a small program that stays in the chip and loads new firmware through the serial
  port. Ours is called optiboot. From then on the firmware goes in through the serial adapter ("Load
  the firmware").
- The fuses, a few settings that the chip keeps apart from its program. A new ATmega328P runs on a
  slow clock of its own, at 1 MHz. The fuses make it run from the 8 MHz crystal.

A chip sold with a bootloader already in it goes through the same steps, as the one on the lessons'
board did.

The USBasp also powers the board through JP6, at 5 V in its original design [14]. That is too much
for some of the things you may have on the board, so follow this order, with the USBasp and the
serial adapter unplugged from the PC:

1. If the serial adapter's wires are on JP4, take them off: the USBasp's 5 V would reach the
   adapter.
2. Leave the board's 20-pin connector empty: NewAE warns that 5 V on the board destroys a
   ChipWhisperer-Lite plugged in there [1].
3. On the USBasp, close the jumper that powers the board: its Readme calls it J1, Power target [14].
   If yours has a jumper for 3.3 V and 5 V in its place, set that one to 5 V: by its Readme, the
   original USBasp programs only 5 V boards [14].
4. Join the USBasp's 10-pin cable to the small adapter with 6 pins, and push the adapter's plug into
   JP6, the right way round ("Build the board").
5. Put your safety glasses on and keep your face away from C6 and C7: one that is the wrong way
   round can burst. Then plug the USBasp into the PC. The board's red LED, marked PWR, lights. If a
   part gets hot or smells, or the LED stays dark, unplug the USBasp at once. Before you plug it in
   again, check the jumper of step 3, the plug on JP6, the joints, and which way round the LED, C6,
   C7 and the chip are ("Build the board"). A C6 or C7 that had power the wrong way round is
   damaged: fit a new one.

![The USBasp on the ISP header, JP4 empty](docs/img/plain_isp.jpg)

Copy two things from the photo: the small adapter's plug on JP6, next to the chip, and JP4, empty,
in the top right corner. The red LED is dark in the photo; yours must be lit. The thick black cables
are probes left from other runs, and this step needs none. The board is our second one, with C2 to
C7 left out ("A second board, with only C1 on its supply").

On Windows the USBasp needs a USB driver, WinUSB, and Zadig [16] installs it:

1. With the USBasp plugged into the PC, open Zadig.
2. Choose Options, List All Devices, and leave the other options as they are.
3. Pick USBasp in the list. Its USB ID, the two numbers a USB device gives for its maker and its
   model, must read 16C0 05DC. **If it reads anything else, do not click the button: it is another
   device, or a USBasp with other firmware.** Zadig would replace the driver of that device, such as
   your keyboard, and that device would stop working until you put its driver back in Device
   Manager.
4. Set the box to the right of the green arrow to WinUSB.
5. Click the big button. Its name depends on the driver that the USBasp has now: Install Driver when
   it has none, Replace Driver when it has another one, and Reinstall Driver when it has WinUSB
   already, as ours had. It can also say Upgrade Driver or Downgrade Driver, for another version of
   WinUSB. Click it whichever it says.

Zadig ends with `The driver was installed successfully.` If nothing in the list reads 16C0 05DC, do
not click: try another USB port or cable first. If your USBasp still shows another ID, take another
USBasp: changing its firmware needs a second programmer [14]. In the second screenshot the button's
small arrow is open. You do not need its other choices.

![Zadig's Options menu](docs/img/zadig_list_all.png)

![Zadig with the USBasp](docs/img/zadig_usbasp.png)

The bootloader is `optiboot_atmega328.hex` from the Arduino AVR core 1.8.8: open [19] and save the
file with GitHub's Download raw file button. If your browser puts it in your Downloads folder, move
it into the `rfsnitch` folder. Then check its SHA-256, a fingerprint of the file's bytes, which must
read `3fe5f1e25110ba20ca8ec7b520c1146417bcf864c80ebd960edeb16efa5b9a61`: on Windows,
`certutil -hashfile optiboot_atmega328.hex SHA256` prints it; on Linux,
`sha256sum optiboot_atmega328.hex`; on macOS, `shasum -a 256 optiboot_atmega328.hex`. If it differs,
save the file again with the Download raw file button. It is built for 16 MHz and 115200 baud (bits
a second), so on our 8 MHz crystal it talks at about 57600 baud, the speed of the avrdude commands
of "Load the firmware".

Now read the chip, to see that the USBasp reaches it. Type this in the `rfsnitch` folder. If
PowerShell does not know `avrdude`, type the `$env:PATH` line of "What to install" first. Our run,
on a new chip:

```
avrdude -c usbasp -p m328p -B 125 -U lfuse:r:-:h -U hfuse:r:-:h -U efuse:r:-:h -U lock:r:-:h
```

```
Set SCK frequency to 8000 Hz
Error: cannot set sck period; please check for usbasp firmware update

Processing -U lfuse:r:-:h
Reading lfuse memory ...
Writing 1 byte to output file <stdout>

0x62
Processing -U hfuse:r:-:h
Reading hfuse memory ...
Writing 1 byte to output file <stdout>

0xd9
Processing -U efuse:r:-:h
Reading efuse memory ...
Writing 1 byte to output file <stdout>

0xff
Processing -U lock:r:-:h
Reading lock memory ...
Writing 1 byte to output file <stdout>
0xff

Avrdude done.  Thank you.
```

If avrdude printed four values that start with `0x`, as in our run, the USBasp reaches the chip,
whatever the values. If it also printed an `Error` line, as ours did, do first what the list of
errors below says about it. Then you can go on. The last line is no proof: avrdude prints
`Avrdude done.  Thank you.` after an error too. lfuse, hfuse and efuse are the chip's three bytes of
fuses, and lock is a byte that can bar access to its memory. A new chip has the data sheet's
defaults: lfuse 0x62, hfuse 0xD9 and efuse 0xFF [8]. The chip on the lessons' board was sold with a
bootloader and had lfuse 0xFF, hfuse 0xDA, efuse 0xFD and lock 0xCF. The write command below set it
up too.

These are the parts of this command and of the avrdude commands that follow:

| In the command | What it says |
|---|---|
| `-c usbasp` | go through the USBasp |
| `-c arduino -P COM5 -b 57600` | go through the bootloader, on the port COM5, at 57600 baud |
| `-p m328p` | the chip is an ATmega328P |
| `-B 125` | go slowly, for a chip that runs at 1 MHz |
| `-U lfuse:r:-:h` | read (`r`) lfuse and show it on the screen (`-`) in hexadecimal (`h`) |
| `-U lfuse:w:0xFF:m` | write (`w`) into lfuse the value typed here (`m`), 0xFF |
| `-U flash:w:FILE:i` | write a .hex file (`i`) into the flash, the memory that holds the chip's program |
| `-D` | do not erase the whole chip first |

If you see an error, find it here. Unplug the USBasp from the PC before you touch a jumper, the plug
on JP6 or the chip, and plug it back in before you type the command again. Do not add the `-F` that
avrdude suggests with some of these errors:

- `Error: cannot set sck period`: your USBasp has older firmware, as ours does, and cannot slow its
  clock down as `-B 125` asks. Ours read the new chip anyway. If yours prints this line, close its
  slow clock jumper and read the chip again, even when it read well: the original USBasp's Readme
  calls it J3 and asks for it when the chip's clock is under 1.5 MHz [14], and a new chip's is
  1 MHz. The line still shows then, and does no harm. If your USBasp has no such jumper, go on if
  the four values came out: ours wrote six new chips with its slow clock off.
- `Error: cannot find USB device with vid=0x16c0 pid=0x5dc`: the PC does not reach the USBasp. Check
  its USB plug, then its driver in Zadig or, on Linux, the udev rule of "What to install".
- `Error: program enable: target does not answer`: the USBasp works, and the chip does not answer
  it. Check that the board's red LED is lit, the plug on JP6, the Power target and slow clock
  jumpers, and that the chip sits in its socket the right way round. If your USBasp also printed
  `cannot set sck period` and has no slow clock jumper, it can be too fast for a new chip: use one
  that has the jumper. A chip that is not new may already need the crystal: check that it and its
  two capacitors are in place.
- `Error: expected signature for ATmega328P is` and three numbers: with
  `Error: invalid device signature` above it, check the same things as for the item before. Without
  it, the chip is another model: read the name printed on it. The lessons use an ATmega328P.

Then write the fuses and optiboot. **This erases the whole chip, and lfuse 0xFF runs it from the
crystal: the 8 MHz crystal and its two 22 pF capacitors must be on the board.** If they are not,
unplug the USBasp, solder them in and plug it back in. With this fuse and no crystal, the chip has
no clock: it runs nothing, and the USBasp cannot reach it until a crystal is in place. By our
reckoning each write also takes the chip a little past two limits of its data sheet, for a few
milliseconds. The chips that we wrote this way worked afterwards, so go on. For later: "What
changes" has the numbers, and a jumper that would avoid it, which we have not tried.

```
avrdude -c usbasp -p m328p -B 125 -U efuse:w:0xFD:m -U hfuse:w:0xDE:m -U lfuse:w:0xFF:m -U flash:w:optiboot_atmega328.hex:i
```

```
Set SCK frequency to 8000 Hz
Error: cannot set sck period; please check for usbasp firmware update
Set SCK frequency to 8000 Hz
Error: cannot set sck period; please check for usbasp firmware update

Processing -U efuse:w:0xFD:m
Reading 1 byte for efuse from input file 0xFD
Writing 1 byte (0xFD) to efuse, 1 byte written, 1 verified

Processing -U hfuse:w:0xDE:m
Reading 1 byte for hfuse from input file 0xDE
Writing 1 byte (0xDE) to hfuse, 1 byte written, 1 verified

Processing -U lfuse:w:0xFF:m
Reading 1 byte for lfuse from input file 0xFF
Writing 1 byte (0xFF) to lfuse, 1 byte written, 1 verified

Processing -U flash:w:optiboot_atmega328.hex:i
Reading 502 bytes for flash from input file optiboot_atmega328.hex
Writing 502 bytes to flash
Writing | ################################################## | 100% 0.39s
Reading | ################################################## | 100% 0.27s
502 bytes of flash verified

Avrdude done.  Thank you.
```

lfuse 0xFF runs the chip from the crystal, hfuse 0xDE starts it in the bootloader, and efuse 0xFD
turns on the reset at low voltage of "The shunt's size" [8].

Now unplug the USBasp and take it off JP6: the lessons do not need it again. The attacks run at
3.3 V, from the serial adapter, which also loads the firmware from now on. The next section wires
it.

### The serial adapter

![The USB-serial adapter on the Notduino](docs/img/plain_uart.jpg)

Ours is a DSD TECH SH-U09C5, a USB-serial adapter with an FTDI chip. Its supply output also powers
the board, so the board needs no other supply. A jumper on the pins under the window in the top of
its clear case picks the voltage, 5 V, 3.3 V, 2.5 V or 1.8 V: put it on the pair marked 3V3, as in
the second photo of this section. The names of the wires are printed next to the cable's plug.

Check the voltage with the multimeter before you wire anything:

1. Put the multimeter's black lead in the socket marked COM and the red one in the socket marked V,
   never in the one for amperes (A). Turn the dial to DC volts, the V with a straight line, on the
   20 V range, or the lowest one above 5 V, if it has ranges.
2. Plug the adapter into the PC.
3. Touch the metal in the end of the adapter's GND wire with the black tip, and the metal in the end
   of its VCC wire with the red one. Do not let the two tips touch each other. The meter must read
   about 3.3 V.
4. Move the red tip to the TXD wire: about 3.3 V too. On some adapters the jumper sets only VCC, and
   TXD stays at 5 V, too much for the chip ("You need"): do not use one of those.
5. Unplug the adapter.

With the adapter unplugged, put its wires on JP4, the board's five-pin header. Go by the names
printed on both. The colors are those of our cable, and yours may differ:

| On the adapter | Our wire | On the board, JP4 |
|---|---|---|
| GND | black | pin 1, GND |
| VCC, at 3.3 V | red | pin 2, 3V3 |
| RXD | green | pin 3, TXD |
| TXD | blue | pin 4, RXD |
| DTR | a separate jumper wire, white: its place on the adapter comes next | pin 5, RST |
| RTS and CTS | orange and white | nowhere: keep their ends off the board |

TXD sends and RXD receives, so these two cross. The 1 and 0 printed next to TXD and RXD on the board
are the Arduino numbers of the chip's pins PD1 and PD0, and have nothing to do with JP4's pin
numbers.

Do not plug the adapter in yet: the DTR wire comes next.

The adapter's DTR pin is on the header inside the case, under the window in its top. A separate
jumper wire, the white one that comes out of the window in the photo below, goes from that pin
straight to RST, JP4 pin 5, with no capacitor. The cable's own white wire is CTS.

![Where the DTR wire comes from](docs/img/plain_dtr.jpg)

The pins inside the case are named on the back of the adapter's board:

![The names on the back of the adapter's board](docs/img/plain_dtr_back.jpg)

Seen from the side, the header has seven pairs of pins. The four pairs nearer the USB plug pick the
voltage, with the jumper on the third, 3V3. DTR# is on the sixth pair, the second from the cable's
end: the pin of that pair nearer the middle of the board, in front in the photo below. On the back,
too, DTR#'s hole is the one in its row nearer the middle of the board.

![The DTR wire seen from the side](docs/img/plain_dtr_side.jpg)

With no capacitor, the chip stays in reset for as long as DTR is on. avrdude 8.1, spa.py and cpa.py
switch DTR on and off to restart the chip, so they work with DTR wired straight; avrdude before 7.2
keeps DTR on while it works, and then the chip stays in reset. A 100 nF capacitor between DTR and
RST works too, as "The capacitor" says: then the chip restarts once each time DTR turns on. With DTR
wired straight, do not press the board's RST button while the adapter is plugged in: the button
would pull the adapter's DTR pin to GND.

Now all five wires are on. Plug the adapter into the PC: the board's red LED, marked PWR, lights. If
it stays dark, unplug the adapter and check the GND and VCC wires.

### Load the firmware

Now load the firmware that the SPA lesson attacks. It asks for a password over the serial port and
answers `OK` or `FAIL`, and its password is `dr3gcl4`. The file is ready in
[firmware/password/](firmware/password/): `password_8mhz.hex`, for a chip at 3.3 V with an 8 MHz
crystal, like ours. The CPA lesson uses another firmware, and you load it the same way when you get
there ("Load the AES firmware").

(The other .hex file there, `password_16mhz.hex`, is for a 5 V board at 16 MHz, such as an Arduino
UNO with a shunt added: "At 16 MHz and 5 V, as on an Arduino UNO". Both files also hold AVR-LibC's
start-up and watchdog code, under its own license:
[firmware/AVR-LibC-LICENSE.txt](firmware/AVR-LibC-LICENSE.txt).)

avrdude [15] sends the file through the serial adapter to optiboot, the bootloader of "A new chip".
It needs the name of your adapter's port:

- On Windows, open Device Manager, Ports (COM & LPT). Unplug the adapter, then plug it in again. The
  line that goes away and comes back is yours, for example COM5. If none does, install the adapter's
  driver ("What to install").
- On Linux the name looks like `/dev/ttyUSB0`, on macOS like `/dev/cu.usbserial-XXXX`. Run
  `venv/bin/python -m serial.tools.list_ports` twice, first with the adapter unplugged and then with
  it plugged in. The new name is yours.
- On Linux, to be allowed to open the port, add your user to the dialout group with
  `sudo usermod -aG dialout $USER` (on Arch Linux that group is `uucp`), then log out and in again.

Type this in the `rfsnitch` folder, with your port in place of COM5:

```
avrdude -c arduino -P COM5 -b 57600 -p m328p -D -U flash:w:firmware\password\password_8mhz.hex:i
```

On Linux and macOS, write the file as `firmware/password/password_8mhz.hex`. Our run ended like
this:

```
Error: programmer is not responding
Warning: attempt 1 of 10: not in sync: resp=0x00
Reading 454 bytes for flash from input file password_8mhz.hex
Writing 454 bytes to flash
Writing | ################################################## | 100% 0.24s
Reading | ################################################## | 100% 0.22s
454 bytes of flash verified

Avrdude done.  Thank you.
```

It worked if the last lines are `454 bytes of flash verified` and `Avrdude done.  Thank you.`. The
`Error` and `Warning` lines before them do no harm. `Avrdude done.  Thank you.` alone does not mean
that it worked: avrdude ends with it after a failure too. If it failed, look for its message here:

- PowerShell does not know `avrdude`: this window needs the `$env:PATH` line of "What to install"
  first.
- `file password_8mhz.hex is not readable`: this window is not in the `rfsnitch` folder. Go into it
  as "Get the code" says, and type the command again.
- `cannot open port`: no port has that name, or another program is using it. Close that program,
  look up your adapter's port again, and put it in the command. On Linux, `Permission denied` after
  it means that your user is not in the dialout group yet: add it as above, then log out and in
  again.
- `Error: cannot obtain SW version`: type the same command again, without the `-B` or the `-F` that
  it suggests. That happened to us once in about 200 runs, and the next one worked.
- `attempt 10 of 10: not in sync`, and then `unable to open port`: the port did open, but the
  bootloader did not answer. Check that the port is your adapter's. Then unplug the adapter and
  check the five wires ("The serial adapter"): TXD and RXD cross, and DTR goes to RST. Check the
  joints of the crystal and of its two capacitors too: the chip does nothing until its crystal runs.
  Then run `avrdude` alone: its last line gives its version, which must be 7.2 or newer with DTR
  wired straight. Plug the adapter back in and type the command again. If it still fails with all of
  that right, the chip may have no bootloader ("A new chip").

An Arduino UNO comes with optiboot, at twice the speed, and
`avrdude -c arduino -P COM5 -b 115200 -p m328p -D -U flash:w:firmware\password\password_16mhz.hex:i`
loads the firmware there.

That is all for this step: go on to "Check the chip". The two folded parts below are for special
cases, and a click opens each.

<details>
<summary>Only if your chip has no bootloader: load the firmware with the USBasp.</summary>

**The command below writes the chip's fuses and erases the whole flash, a bootloader too.** If your
chip has a bootloader, the serial adapter can no longer load firmware after it. With lfuse 0xFF the
chip runs from its crystal, so the crystal must be on the board. If it is not, unplug the board from
the PC before you solder it in. With hfuse 0xD9 the chip starts at the firmware, with no bootloader.

Connect the USBasp [14], or another ISP programmer, with the steps of "A new chip": the serial
adapter's wires off JP4 first, the 20-pin connector empty, and the board powered at 5 V from the
USBasp. Its Readme says that it can program only 5 V boards, unless you add a level converter. Once
the command below has worked, unplug the USBasp from the PC and take it off the board. Then put the
serial adapter's wires back and plug the adapter in. This way also loads the firmware with no serial
adapter, but spa.py and cpa.py need one to talk to the chip. From the `rfsnitch` folder:

```
cd firmware\password
avrdude -c usbasp -p m328p -B 125 -U efuse:w:0xFD:m -U hfuse:w:0xD9:m -U flash:w:password_8mhz.hex:i -U lfuse:w:0xFF:m
cd ..\..
```

On Linux and macOS the folders are `firmware/password` and `../..`. If avrdude says it cannot set
the SCK period, the USBasp has older firmware: for a new chip, unplug the USBasp, close its slow
clock jumper, plug it back in and type the three lines again. The message still shows then, and does
no harm.

</details>

<details>
<summary>Only if you want another password: build the .hex files yourself.</summary>

To build the .hex files yourself, you need avr-gcc 8 or newer and AVR-LibC [17]. On Ubuntu 26.04,
`sudo apt install gcc-avr avr-libc make` installs avr-gcc 14.3.0 and AVR-LibC 2.2.1, which rebuild
this repository's .hex files byte for byte. The avr-gcc of Ubuntu 24.04 and of the Arduino IDE is
7.3.0, too old. On Windows, Ubuntu 26.04 runs in WSL, the Windows Subsystem for Linux:
`wsl --install -d Ubuntu-26.04` installs it, as Microsoft's guide says
(https://learn.microsoft.com/en-us/windows/wsl/install). The first time on a PC, that command may
set up only WSL and ask for a restart: restart the PC and run it again. In that Ubuntu, run
`sudo apt update` before the `apt install` line above. Then, in PowerShell, type
`wsl -d Ubuntu-26.04 make` for each `make` below. In `firmware/password/`, `make` writes both .hex
files again, and `make PASSWORD=abc12` builds them with another password, of 2 to 16 characters from
`a` to `z` and `0` to `9`. avr-gcc 8 to 13 prints warnings, and the files it writes work. With
avr-gcc 15 or 16 the password check runs slower, so at 8 MHz use at most 12 characters: spa.py's
capture ends 24 µs after the trigger. Without make, run these four lines in `firmware/password/`,
one at a time, with your password in place of `dr3gcl4`, and stop at the first error:

```
avr-gcc -mmcu=atmega328p -O2 -Wall -Wextra -std=gnu11 -DPASSWORD=dr3gcl4 -DF_CPU=8000000UL -o password_8mhz.elf password.c
avr-objcopy -O ihex -R .eeprom password_8mhz.elf password_8mhz.hex
avr-gcc -mmcu=atmega328p -O2 -Wall -Wextra -std=gnu11 -DPASSWORD=dr3gcl4 -DF_CPU=16000000UL -o password_16mhz.elf password.c
avr-objcopy -O ihex -R .eeprom password_16mhz.elf password_16mhz.hex
```

</details>

### Check the chip

The chip talks at 38400 baud, 8N1: 8 data bits, no parity bit and 1 stop bit. To check it, open the
port in a serial terminal, a program that shows what the chip sends and sends what you type.
pySerial, one of the Python packages you installed, has one, miniterm.

With DTR wired straight to RST, as ours is, miniterm is different from avrdude: it switches DTR on
when it opens the port, and then the chip stays in reset, silent, until the terminal closes. Give it
`--dtr 0`, which keeps DTR off:

```
venv\Scripts\python -m serial.tools.miniterm --dtr 0 COM5 38400
```

Opening the port may restart the chip, and then `password` and `pw: ` show about 2 s later. On
Windows it usually does not, and nothing shows. Wait 2 s before you type, in case it did: until then
the chip's bootloader reads what you type. Then type a password and press Enter (nothing shows while
you type), and the chip answers `OK` or `FAIL`. Ctrl+] closes miniterm, and so does closing its
window. If the chip stays silent, check that the adapter's TXD and RXD cross to the board's RXD and
TXD, that the port is the adapter's, that you gave `--dtr 0`, and that the build you loaded is the
one for your crystal. To move a wire, close miniterm, unplug the adapter, move the wire, plug the
adapter back in and try again. To check that the DTR wire is on DTR#, open miniterm without
`--dtr 0` and type a password: the chip must stay silent, held in reset. Close it, open it again
with `--dtr 0`, wait 2 s and type the password again: now the chip must answer. Close miniterm
before you run avrdude, spa.py or cpa.py.

On Windows only one program at a time can open a serial port. On Linux and macOS, spa.py and cpa.py
stop with an error while miniterm has the port, but avrdude opens it too, and then each may get only
part of what the chip sends.

With a 100 nF capacitor in the DTR wire, leave `--dtr 0` out. Opening the port then restarts the
chip: wait about 2 s for `password` and `pw: ` before you type.

### Let Python reach the oscilloscope

Switch the oscilloscope on, and connect the USB port at its back to the PC with its USB cable. The
other way is the LAN, the last item below.

- spa.py and cpa.py set up the oscilloscope themselves, but leave two settings of its trigger menu
  to you: keep Coupling at DC and Noise Reject at Off. To see them, press Setup among the trigger
  buttons: they are in the menu along the bottom of the screen, as the screen in "Run the SPA
  yourself" shows.
- On Windows on ARM, pip may leave out libusb, the USB library that spa.py and cpa.py use. Then
  they find no oscilloscope over USB and say `No backend available`: use the LAN, which needs no
  libusb. We have not tried such a PC.
- Over USB on Windows, the oscilloscope needs the WinUSB driver, in place of the driver that
  NI-VISA, National Instruments' software for instruments, would use; you do not need NI-VISA. Zadig
  [16] installs WinUSB. Pick the oscilloscope in its list by its USB ID, the two numbers a device
  gives for its maker and its model. spa.py and cpa.py look for F4EC or F4ED as the first one; ours
  reads F4ED EE3A, the 62701 and 60986 of the run in "Run the SPA yourself" written in hexadecimal.
  If it is not in the list, choose Options, List All Devices. If it is still missing, see that the
  USB port of the oscilloscope is set to USBTMC: press Utility, then IO Set, then USB Device [11].
  Then pick WinUSB and click the big button, as for the USBasp ("A new chip"). Never pick another
  device, such as the keyboard or the USB-serial adapter: WinUSB would replace that device's driver
  too, and the device would stop working until you put its driver back in Device Manager. A program
  that reaches the oscilloscope over USB through NI-VISA stops finding it too, until you put back
  the driver that NI-VISA uses.

  ![Zadig with the oscilloscope](docs/img/zadig_siglent.png)
- Over USB on Linux, a udev rule (a file that tells Linux who may open a device) lets a normal user
  open it, as the dialout group does for the serial port ("Load the firmware"); spa.py and cpa.py
  print both when they need them.
- Over the LAN, give its address, for example `--scope 192.168.1.50` to spa.py and cpa.py and
  `--lan 192.168.1.50` to findscope.py, or put it in the `RFSNITCH_SCOPE_LAN` environment variable
  (in PowerShell, `$env:RFSNITCH_SCOPE_LAN = "192.168.1.50"`; on Linux and macOS,
  `export RFSNITCH_SCOPE_LAN=192.168.1.50`; each is set only in the window you type it in). The PC
  and the oscilloscope must be on the same network: plug the oscilloscope's LAN port into the router
  the PC is on. On the oscilloscope, press Utility, then IO Set, then IP Set. Turn DHCP on there, so
  that the router gives it an address, press Save, and read the address [11]. If the oscilloscope
  does not answer at that address, switch it off and on with its LAN cable in: ours needed that four
  times. The oscilloscope asks for no password, so anyone on that network can change its settings.
  Use a router of your own, never a shared network such as a school's.

`venv\Scripts\python findscope.py` says which oscilloscope it found and how, in its last line, like
`scope: Siglent Technologies SDS1202X-E over USB (USB0::62701::60986::<serial number>::0::INSTR)`.
When it finds none, its message ends with what to check.

### The probes

The photo at the start of "With only an oscilloscope" shows the probes on. The drawing shows the
same board the same way round, with the same numbers.

![Where each probe and wire goes, drawn](docs/img/setup_standard.png)

Follow these steps. The board stays off until step 7:

1. Unplug the serial adapter from the PC ("Good habits").
2. Switch the first probe to 10X and plug it into channel 1, with no 50 Ω terminator there. If you
   have never used this probe, compensate it now, as "Compensate a new probe" says below.
3. Put its ground clip on the GND test point next to the RST button, and on no other point ("The
   oscilloscope's ground" says why).
4. Hook its tip on the loop of T.VCC, the test point at the chip's end of R1. Hook it low, as close
   to the board as it goes (on ours, next to the loop's white base), as in the photo.
5. Switch the second probe to 1X and plug it into the EXT input. Put its ground clip on the same GND
   test point, and hook its tip on the loop of T.TRIG. If your board has no loop there, hook it on
   the pin marked 0 on JP3, next to T.TRIG: both are the chip's pin PC0.
6. Pull gently on each probe: its hook must hold the metal. Several times ours did not, and the
   chip's signal shrank, to about half its size at worst. Check it again each time you solder or
   move wires nearby.
7. Plug the serial adapter back into the PC.
8. With the password firmware on the chip, check T.VCC with the multimeter on DC volts, its black
   lead on the GND test point and its red lead on T.VCC's loop. It should read between 3.0 V and
   3.3 V. Ours reads about 3.07 V. If it reads more than 3.3 V, the adapter is set to a higher
   voltage: unplug it, put its jumper back on 3V3 ("The serial adapter"), plug it back in and read
   again.

If T.VCC reads less than 3.0 V, the chip may reset itself: it does so when its supply drops below a
level between 2.5 V and 2.9 V. Try this, in order:

1. Check that the adapter is set to 3.3 V. If it is not, unplug it, put its jumper on 3V3 and plug
   it back in.
2. Read T.VCC again with the multimeter, its leads on clean metal.
3. Unplug the serial adapter and take the probes off the board. Then measure R1 and R5 with the
   multimeter on ohms, its tips on the two joints of each. Once the reading is steady, both must
   read about 51 Ω, or R1 about 10 Ω if you changed it for the pickup. If one does not, one of its
   joints is bad, or it is a resistor of another value: heat the joint again and add a little
   solder, or take the resistor out as step 4 says and solder one of the right value in its place.
   After the repair, put the probes back on, plug the adapter back into the PC and read T.VCC again.
4. If both are right and T.VCC is still low, take R5 out, with the adapter unplugged, the probes off
   the board and your safety glasses on. Cut it off with the side cutters and leave its two legs
   standing. Heat the joint of one leg, and when the solder melts, pull the leg out with tweezers.
   Never pull before it melts: the copper ring around the hole can come off with it. Do the same
   with the other leg. If a hole stays full, lay desoldering braid on it and press the iron on the
   braid until it soaks up the solder. Then solder a short wire into the two holes, see that its
   solder joins no other pad, put the probes back on, plug the adapter back into the PC and read
   T.VCC again.

Apart from the two trigger settings of "Let Python reach the oscilloscope", you set nothing on the
oscilloscope for the lessons. The commands of both lessons have the option `--probe`: with it,
spa.py and cpa.py put channel 1 in AC coupling, at 0.1 V a division. AC coupling puts a capacitor in
the oscilloscope's input: the steady 3.07 V stays out, and only the changes come through. (This is
channel 1's coupling. The trigger menu's Coupling stays at DC.) The programs also tell the
oscilloscope that the probe is at 10X, so that the screen shows the voltage at its tip.

They cannot move the switches on the probes, so check them yourself. Channel 1's probe stays at 10X:
at 1X ours, a Siglent PP215, passes only up to 6 MHz [20], less than the chip's 8 MHz clock, and
weakens the chip's fast changes. The trigger probe is at 1X, so that EXT sees the trigger pulse at
its full height, about 3 V. spa.py and cpa.py trigger at 0.15 V, far below that. A ground spring in
place of the clip, or a coax cable in place of the probe, picks up much less radio ("Less noise: a
ground spring or a coax cable").

#### Compensate a new probe

To compensate a probe is to tune it to your oscilloscope, so that it shows fast changes at their
right size. Do it once, with the probe at 10X in channel 1 and off the board [11]:

1. At the bottom right of the oscilloscope's front are two small metal contacts. The upper one is
   the probe compensation output, which gives a test signal, and the lower one is ground. Put the
   probe's ground clip on the lower one, then its tip on the upper one.
2. Press Auto Setup. The test signal shows: a wave that jumps up and down. Look at its corners.
3. If they are rounded, or have a peak, turn the screw in the small hole on the probe with a plastic
   screwdriver until they are square.

#### Read T.VCC on the oscilloscope

The multimeter is enough. If you want to see T.VCC on the screen too:

1. Press Auto among the trigger buttons. Now the screen runs although the chip sends no trigger
   while it waits.
2. Press the channel 1 button, and set Coupling to DC and Probe to 10X. At 1X, its default, the
   screen shows a tenth of the voltage.
3. Turn channel 1's scale to 1 V a division.
4. Press Measure, then Type. Turn the Intensity/Adjust knob to Mean, the average, and push it.

This reading can be one or two tenths of a volt off, and a probe with a poor contact can read low
("Setup problems we met"). spa.py and cpa.py put their own settings back when they start.

## SPA: a password from the power trace

SPA looks straight at the power a chip uses while it works [6]. When the path the code takes
depends on a secret, the power trace can show that path, and so the secret.

In this lesson a chip checks a password, and we find the password one character at a time,
without knowing it.

The check stops at the first wrong character, so each right character keeps the chip busy a little
longer: 1.25 µs on our chip. The power trace shows when the check stops. To see that, we need clean
captures.

### A power trace

![One capture of the attempt "0" through the probe](docs/img/probe_spa_1_one_capture.png)

This is one capture through the 10X probe while the chip checks a wrong password, "0", as it came
from the oscilloscope. It swings around 0 V because channel 1's AC coupling keeps the steady 3 V of
T.VCC out and lets only its changes through ("The capacitor"). The bursts follow the chip's clock:
the black bar is 125 ns, one tick at 8 MHz. More current pulls T.VCC down, so the bursts show as
dips: a deep one at every tick, and a smaller one about half a tick later. The two deepest dips, at
0 µs and 2.25 µs, come with the start and the end of the trigger pulse, when the trigger pin
switches, and have nothing to do with the check ("What the probe sees" and "Along the supply" say
how we know). From its lowest point to its highest, the part shown spans 104 mV at the probe tip;
the 10X probe divides that by 10, so the oscilloscope's input sees about 10 mV.

### The trigger

The oscilloscope has to know when to record. Our firmware raises its pin PC0 for 2.25 µs (18 ticks
at 8 MHz), the yellow band above, just before it checks the password. The trigger probe joins that
pin to the oscilloscope's EXT input, and the oscilloscope puts time 0 at the rising edge, the moment
when the pin goes high. So time 0 is almost the same point in the program in every capture, and we
can compare captures sample by sample ("Lining up the captures" deals with the "almost"). The
oscilloscope also keeps the 4 µs before the edge.

The pulse always has the same length, whatever you type, so it gives nothing away by itself.

### Noise, and why we average

A real bench is noisy, and no two captures of the same attempt come out alike:

![Noise: one capture, the average of 64, and what is left](docs/img/probe_spa_2_noise.png)

At the top is one of 64 captures of the attempt "0", the median one by its noise: sorted by how
noisy they are, one of the two in the middle. In the middle of the figure, the average of all 64; at
the bottom, the top one minus the average: the noise, and one dip near 7 µs. Every capture has such
a dip, somewhere from 5.6 µs to 7.2 µs after the trigger, when we think the chip starts to send its
answer, FAIL ("Probe points and the trigger probe"). Its moment changes from one capture to the
next, so the average keeps only a blur of it.

To average captures, we add them sample by sample and divide by how many there are. The chip's
pattern is the same in every capture, so it stays as it is. The noise goes up in some captures and
down in others at the same moment, so most of it cancels out: random noise added up 64 times grows
only about √64 = 8 times, so the average keeps an eighth of it. We measure the noise as rms (root
mean square), a kind of average size of the wiggles: square each sample of the noise, average the
squares, and take the square root. Each of these captures was 3.5 mV to 6.7 mV rms away from the
average, 3.78 mV the median one and 4.20 mV for all 64 taken together, and the noise left in the
average of the 64 was about 0.55 mV rms, close to an eighth of 4.20 mV. M is spa.py's name for the
number of captures it averages for each attempt.

Most of this noise is faster than the chip's work. From 80 MHz to 110 MHz, around the band of FM
radio, the 64 captures carried a median of 2.7 mV rms, against 3.78 mV in all: radio stations ("What
the probe sees" looks closer).

### The filter

The chip's bursts repeat 8 million times a second, every 125 ns, with faster wiggles inside each
tick. The radio is far faster, and a slow wander of the supply would be far slower, so filters can
take both away and keep most of the chip's part. spa.py uses a high-pass filter, which lets the fast
part through: it weakens what is slower than 0.5 MHz, anything that repeats less often than once
every 2 µs, and takes away almost all of what is slower than 0.3 MHz.

spa.py and cpa.py have a second filter, a low-pass filter, which works the other way round: it
keeps what is slower than about 10 MHz, the 8 MHz ticks of these lessons included. They leave it
off unless you add `--low-pass` to the command. It works on the captures in the PC, after the
oscilloscope has sent them, so the oscilloscope's screen does not change. The oscilloscope's
20 MHz bandwidth limit ("Words you will meet"), which spa.py and cpa.py turn on, also weakens what
is fast, but it starts at a higher frequency and takes less away. The low-pass filter takes a
little off 8 MHz already, weakens what is faster than 10 MHz, anything that repeats more often than
once every 100 ns, and takes away almost all of what is faster than 17 MHz. With the high-pass and
the low-pass filter together, what is left lies mostly between 0.5 MHz and 10 MHz. What repeats
once a tick, 8 MHz, keeps 86 % of its size, but the faster wiggles inside each tick go, so the
bursts come out smaller.

![The filters on the noise of one capture](docs/img/probe_spa_3_filter.png)

On our board the high-pass filter takes little away: the capacitors hold R1's supply end nearly
still ("The board"), and the noise of the typical capture carried only 0.8 mV rms below 0.5 MHz.
Where an LED blinks on the supply, as in a later part, it takes the LED's slow swings away ("Noise
on purpose: the LED"). The low-pass filter takes most of the rest: from 4 µs before the trigger to
24 µs after it, the typical capture was 3.67 mV rms away from the average after the high-pass
filter, and 0.87 mV after both. It also makes the chip's bursts smaller: from 2.6 µs to 8 µs the
average of the 64 spans 77 mV after the high-pass filter, and 52 mV after both. So the noise falls
to about a quarter and the chip's bursts only to about two thirds: the chip stands out more. The dip
near 7 µs keeps part of its depth.

The lessons add `--low-pass` to every spa.py and cpa.py command because of the FM radio in the
probe's captures. The FM band runs from 87.5 MHz to 108 MHz in most countries ("What the probe
sees"). When that radio is strong, spa.py needs fewer captures with the option, so the run is
shorter: one afternoon it took 425 and 581 captures with it, and 2,271 and 1,893 without it. Two
hours later, with about half as much radio, the option made no clear difference ("Run the SPA
yourself"). Where the rest of this README speaks of spa.py's or cpa.py's filter, it means the
high-pass filter.

### Lining up the captures

The oscilloscope takes a sample every 2 ns, on its own clock. The trigger edge comes from the chip,
so it can fall anywhere between two samples, and the chip's ticks fall at a slightly different place
among the samples in every capture. In 64 captures of the same attempt, the shifts spread over
2.4 ns, a little more than one sample, with a standard deviation of 0.6 ns. A standard deviation
tells how much numbers spread around their average. On a steep edge of the trace, even a shift of
1 ns changes the value of a sample a lot, so captures that are not lined up blur their average.

![The same edge in 16 captures](docs/img/probe_spa_4_align.png)

On the left, the same edge in 16 captures, as they came: they do not fall on top of each other.
spa.py lines up every capture with the first one; its output calls this the alignment. It compares
both over the 2 µs after the trigger, where the chip runs the same instructions every time, in
copies that a 40 MHz low-pass filter has cleared of most of the noise and the FM radio. It slides
one copy up to 8 samples each way, keeps the shift that matches best and refines it to a fraction of
a sample. Then it shifts the capture back, working out the values between samples with straight
lines. On the right, the same 16 captures after that. Lined up, the median one of the 64 captures
was 3.3 mV rms away from their average instead of 3.78 mV, most of that drop above 80 MHz, where the
straight lines smooth the fastest noise.

A ChipWhisperer can take its samples in step with the target's clock. NewAE calls this
"synchronous to the target's clock" and says it "helps attacks succeed at much lower sampling
frequencies than a conventional oscilloscope" [21]. With an ordinary oscilloscope, we line the
captures up in software instead.

From here on in this lesson, every figure shows the captures the way spa.py uses them: lined up,
averaged (16 captures for each attempt in the figures; spa.py starts with 1) and filtered by both
filters, as `--low-pass` asks.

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

It counts the characters that match, from the first one, and stops at the first one that does not.
If the first character is wrong, it stops at once. If it is right, the loop goes around once more to
look at the second one. Each round spends 10 ticks on its instructions, the steps of the program:
two loads of 2 ticks each, which fetch a byte from memory into a register, a compare that skips one
instruction (2 ticks), an add (`subi r24, 0xFF`, which subtracts 255: in a byte, that is the same as
adding 1) and a compare (1 tick each), and the jump back (2 ticks). The tick counts come from the
data sheet's instruction set summary [8], and the instructions from the firmware itself:
`avr-objdump -D -m avr5 firmware/password/password_8mhz.hex` lists them; avr-objdump comes with
avr-gcc ("Load the firmware"). At 8 MHz, 10 ticks are 1.25 µs.

All the times in this lesson are for the 8 MHz build in this repository, made with avr-gcc
14.3.0. The 16 MHz build has a 34-tick pulse (2.125 µs), its right and wrong attempts move apart at
2.75 µs, and each right character adds 0.625 µs.

In C, a byte of value 0 marks the end of a text. `sizeof(password)` counts that zero too, so the
loop also checks that the attempt ends where the password does: only the whole password gets `OK`.
The password is `dr3gcl4`. The attack does not know it.

### A wrong and a right first character

![A wrong and the right first character](docs/img/probe_spa_5_two_attempts.png)

Two attempts: "a" (wrong) and "d" (right). Here we use what we know of the password, to show the
idea. Until about 3.4 µs the two lines almost match: the chip runs the same instructions. The small
differences there come partly from the data: the character it loads, and what the previous attempt
left in a register (see "Each right character shows up later"). The rest comes from the high-pass
filter, which spreads a little of the difference that starts at 3.5 µs to earlier times. At
3.375 µs, 27 ticks after the trigger, the chip compares the first character with the password's.
From the next tick, 3.5 µs, it runs different instructions: with "d" it goes around the loop again,
and the lines move apart.

### Try every candidate

The password is made of `a` to `z` and `0` to `9`: 36 possible characters. For the first
position, we try all 36, and also a reference: an attempt that can never be right, "~", which is not
one of the 36. Then we subtract the reference's trace from each candidate's trace, sample by
sample:

![Each candidate minus the reference](docs/img/probe_spa_6_subtract.png)

The 35 wrong candidates stop where the reference stops, so their difference stays near zero,
with small bumps from the data. The right one, "d", does not.

### A score for each candidate

To let the computer choose, we give each candidate a score, as NewAE's lab does [2]: how far its
difference from the reference goes from zero, up or down, added up over 8 µs. The difference of "d"
lasts from 3.5 µs to about 9 µs in the figure above. That is longer than the 1.25 µs of one more
round, because with "d" the chip also hands its answer to its serial port 10 ticks later. Then, in
both attempts, it waits for that port in a loop of 5 ticks. The 10 ticks are two rounds of that
loop, so the two traces look the same again, and more samples would add only noise. For the first
character, the attack does not know yet where the difference starts, so spa.py adds up the 8 µs
after the trigger, which hold most of it:

![The score of each candidate, first character](docs/img/probe_spa_7_scores_first.png)

"d" scores 7.0 times the average wrong candidate: the figure divides each score by that average, so
7.0 is a ratio. To decide, spa.py takes the leader, the candidate with the highest score, and works
out the average and the standard deviation of the other 35 scores. It accepts the leader only when
it stands more than 5 standard deviations above that average. In the figure the average is 1 and one
standard deviation is about 0.25, so the dashed line is near 1 + 5 × 0.25 = 2.25, and "d" stands
(7.0 - 1) / 0.25 = 24 standard deviations above the average. That count is the sigma that spa.py
prints. One capture with a burst of noise can still lift a wrong candidate past 5. So spa.py
captures the leader and the reference M more times each. It takes the leader only if it again stands
more than 5 standard deviations above the others, and still more than 2 when the others are compared
with the new reference too. If no candidate passes all of this, it averages twice as many captures
and tries again, up to 256, and then stops with an error. A wrong character can still pass by luck,
and then the chip stops at it in every attempt of the next position, where only noise can win. So
when a position has doubled M twice with no winner, spa.py goes back and tries the previous position
again with that M. If the same character wins there again, spa.py keeps it. The last character needs
no sigma: spa.py takes the one that the chip answers `OK` to.

### The next character

Now we know the first character. For the second one, the reference is "d~" and the candidates are
"da" to "d9". The first character is right in all of them, so until the second check, they all run
the same instructions. spa.py adds up the score over the 8 µs from the point where the last right
character showed up. It looks for that point in the traces: the first sample from which the winner's
difference stays more than 5 standard deviations above the other candidates' for one tick. The
high-pass filter spreads a little of each difference to before its start, and noise moves the point
too: in the eight runs of "Run the SPA yourself", the points that set the next window were up to
0.8 µs early or 1.0 µs late. For the figure below, the point came at 3.45 µs, just before "d" showed
up at 3.5 µs, and the 8 µs from there held most of the next character's difference:

![The score of each candidate, second character](docs/img/probe_spa_8_scores_second.png)

"dr" wins, at 12.5 times the average wrong one. We go on like this, one position at a time.

### Each right character shows up later

![Each right character](docs/img/probe_spa_9_each_character.png)

Each line is a right prefix, the first characters of the password, minus its reference: "d" minus
"\~", "dr" minus "d\~", and so on. Each line looks like the one above it, moved 1.25 µs later: one
more round of the loop, 10 ticks. The black marks come from the code: 3.5 µs for the first
character, and 1.25 µs more for each one after it. The bumps near 3 µs, the same in every line, come
from the previous attempt. When a check stops, a register keeps the last byte it compared: after a
right prefix such as "dr", the zero that ends the text; after its reference "d\~", the "\~". In the
next attempt the loop loads the first character into that register, and the current depends a little
on how many 1 bits the register held before: the zero has none, "\~" has six. We sent each attempt
17 times in a row and kept the last 16, so the previous attempt was the same one. When the whole
password is right, the chip answers `OK`, and the attack stops.

### The answer leaks too

The chip also hands its answer to its serial port 10 ticks later for each right character, so
the time of the answer can leak the password too, as in Kocher's timing attacks [5]. spa.py does
not time the answer.

### Run the SPA yourself

With the bench of "With only an oscilloscope" and the password firmware on the chip ("Load the
firmware"), from the `rfsnitch` folder:

```
venv\Scripts\python spa.py --port COM5 --probe --low-pass
```

Put your port in place of COM5; on Linux and macOS, run `venv/bin/python` with a port like
`/dev/ttyUSB0` or `/dev/cu.usbserial-XXXX`. This is a real run on our board, the bench of the photo
at the start of "With only an oscilloscope":

```
scope: Siglent Technologies SDS1202X-E over USB (USB0::62701::60986::<serial number>::0::INSTR)
auto offset, probe at +0 V: -0.072 to +0.044 V (-0.064 to +0.036 V at 0.05 and 99.95 %), the larger peaks negative, 2.1 times the others
auto offset: +0.02 V, the window -0.520 to +0.476 V
position 0: 'n' at 8.9 sigma and -0.2 on new captures, M = 1, 6 s
no character stands out at position 0: again with M = 2, 74 captures, about 11 s
position 0: 'd' at 43.5 sigma and 44.3 on new captures, M = 2, 11 s
position 1: 'r' at 40.0 sigma and 41.1 on new captures, M = 2, 11 s
position 2: '3' at 11.7 sigma and 12.0 on new captures, M = 2, 11 s
position 3: 'g' at 4.8 sigma, M = 2, 11 s
no character stands out at position 3: again with M = 4, 148 captures, about 22 s
position 3: 'g' at 9.5 sigma and 10.4 on new captures, M = 4, 23 s
position 4: 'c' at 18.7 sigma and 18.7 on new captures, M = 4, 23 s
position 5: 'l' at 51.2 sigma and 52.5 on new captures, M = 4, 23 s
position 6: '4', and the target answered OK, M = 4, 21 s
password: dr3gcl4
963 captures in 140 s
alignment: the captures moved up to 1.38 ns, with a standard deviation of 0.57 ns
```

#### What spa.py prints

This is what each line says:

| Line | What it says | In a good run |
|---|---|---|
| `scope:` | The oscilloscope that spa.py found, and how the PC reaches it | It names yours |
| `auto offset, probe at +0 V:` | Ten trial captures ("probe" means a trial here) at an offset of 0 V: their lowest and highest voltage and, in parentheses, the same without the lowest and the highest 0.05 % of the samples. Measured from the median of the samples, which the line does not print, that second range goes 2.1 times as far down as up | Some tens of mV on each side of 0. The larger peaks are negative, because the chip's bursts show as dips |
| `auto offset: +0.02 V, the window` | The offset that puts the signal in the middle of what the oscilloscope can record, and the lowest and highest voltage that it then records | No warning at the end of the line |
| `position 0: 'n' at 8.9 sigma and -0.2 on new captures, M = 1, 6 s` | Position 0 is the first character, M is how many captures spa.py averages for each attempt, and 6 s is the time that all the captures for this line took. `n` led at 8.9 sigma, which is 8.9 standard deviations above the average of the others, but on new captures it came out a little under that average. It was noise, so spa.py does not take it | Both numbers above 5, as in the line of `d`: spa.py takes the character |
| `no character stands out at position 0: again with M = 2, 74 captures` | The same position again, with 2 captures of each of its 37 attempts, the reference and the 36 candidates: 2 × 37 = 74. The next positions start at this M | A few of these lines are normal |
| `position 6: '4', and the target answered OK` | The last character: it needs no sigma | It comes once, at the end |
| `963 captures in 140 s` | What the whole run took | At least 271 captures for this password, all at M = 1: 7 × 37, and 6 × 2 for a new capture of each of the first six leaders and of its reference |
| `alignment:` | How far the captures moved to line up with the first one, and the standard deviation of those shifts ("Lining up the captures") | Up to about 2 ns, with a standard deviation near 0.6 ns. A slow run of ours, on another board, found the password with 5.8 ns and 1.6 ns |

At position 3 the right `g` led at only 4.8 sigma, under 5. So spa.py did not test it on new
captures, its line has no number for them, and M went to 4 for the rest of the run. When spa.py goes
back one position, it prints a line with `position 1 again with M = 4`.

#### Our other runs

We ran spa.py four times in a row on the bench of the run above: with `--low-pass`, without it
twice, then with it again, so that a change that builds up slowly on the bench would affect both
kinds of run alike. Two hours later, after other tests and with the probe hooked on again, we ran
all four once more; the run above is the first of those. Every run found the password: with the
option, 425 and 581 captures the first time and 963 and 579 the second; without it, 2,271 and 1,893,
then 503 and 1,197. Between the two sets, the FM radio in the probe's captures, 5.2 mV to 5.3 mV rms
from 80 MHz to 110 MHz at first, fell by about half. Five times, a wrong character stood above 5
sigma at M = 1, at 5.6 to 8.9, but reached only -0.6 to 0.5 on new captures, so spa.py did not take
it.

On that bench we also ran the lesson's command on five passwords that nobody knew. A script of ours
drew each one at random, 4 to 12 characters from `a` to `z` and `0` to `9`, built it with the
Makefile of [firmware/password/](firmware/password/) and wrote down only its SHA-256, a fingerprint
that does not show the password; we did not open the .hex files, which only avrdude read, to load
the chip. spa.py found all five, with 154 to 696 captures in 23 s to 103 s: the chip answered `OK`
to each, and the SHA-256 of each password matched the one written down.

#### The screen after a run

When the run ends, the oscilloscope shows the last capture, with the settings spa.py gave it:

![The oscilloscope's screen after a run of spa.py](docs/img/screen_spa_probe.png)

At the top, 2 µs a division; at the top right, 500 MSa/s and 14.0 kpts, 14,000 points. On the right,
the trigger on EXT, on a rising edge, at 150 mV, and channel 1 in AC coupling at 1 MΩ, at 10X, 100
mV a division and an offset of 20 mV. The menu along the bottom is the trigger menu: Coupling at DC
and Noise Reject at Off, the two settings that "Let Python reach the oscilloscope" asks you to leave
as they are.

#### If spa.py does not find the password

- Ctrl+C stops a run after the capture in progress. Before you move a probe or a clip, unplug the
  serial adapter from the PC ("Good habits"). Plug it back in before the next run.
- If the `auto offset` line ends with a warning that the traces span only a few codes, check that
  the probe's hook holds the metal of T.VCC ("The probes").
- If spa.py's output mentions `a larger volts per division`, the signal went past the edge of the
  oscilloscope's window or came close to it ("The oscilloscope records a window of voltages"). Add
  `--volts-per-div 0.2`, one step above the 0.1 that `--probe` sets. Use the option, not the
  oscilloscope's scale knob: spa.py sets the scale itself. cpa.py warns the same way and takes the
  same option.
- If spa.py says there is no trigger, check the trigger probe: its hook on the loop of T.TRIG, its
  ground clip on GND and its plug in EXT.
- If spa.py stops with `at the end of the search`, check that the probe's hook holds the metal of
  T.VCC, then the trigger probe, as the item above says. In our runs spa.py stopped with that
  message when the signal was weak, when we had just moved the 10X probe's tip, and when the trigger
  probe had worked loose, which moved captures farther than the 8 samples (16 ns) that spa.py slides
  a capture each way. The template in that message is the first capture, which spa.py lines the
  others up with ("Lining up the captures").
- If M keeps doubling, check that you gave `--low-pass`: in our runs above, M went up to 8 without
  it, and up to 4 with it. If it keeps doubling with `--low-pass` too, check that the probe's switch
  is at 10X and its hook holds the metal of the test point ("The probes"), and try the ground spring
  or the coax cable ("Less noise: a ground spring or a coax cable").
- "Setup problems we met" has more of what went wrong on our bench.

#### What spa.py does, and its options

spa.py does all the steps of this attack:

1. It finds the oscilloscope, resets the chip and waits for its `password` line.
2. It sets up the oscilloscope: with `--probe`, channel 1 in AC coupling, the probe at 10X and 0.1 V
   per division, with its 20 MHz bandwidth limit on, 14,000 samples at 500 MSa/s from 4 µs before
   the trigger to 24 µs after it, and the trigger on EXT, rising, at 0.15 V. It centers the offset
   on a few captures of the target.
3. For each position, it captures the reference and the 36 candidates, M times each (M is 1 to start
   with). It lines up each capture, averages the M captures of each attempt, filters the average and
   gives each candidate its score over 8 µs.
4. It keeps the leader when it stands more than 5 standard deviations above the others, and again on
   new captures of it and of the reference ("A score for each candidate" has the full test); if not,
   it doubles M and tries the position again. After two doublings with no winner, it goes back and
   tries the previous position again.
5. It takes the last character when the chip answers `OK` to it, and stops.

`--averages M` starts with more captures per attempt. `--raw` leaves out the alignment and the
high-pass filter, and `--low-pass` adds the low-pass filter; both filters are in "The filter", and
spa.py stops with a message if you give `--raw` and `--low-pass` together. `--save FILE` keeps the
averaged traces of each position, as spa.py scored them, in a new NumPy file.
`venv\Scripts\python spa.py --help` lists the others.

The first lesson ends here: the chip gave its password away through its current. The next lesson
takes an AES key, on the same bench, with another firmware and another attack.

## CPA: an AES key from many power traces

CPA is short for Correlation Power Analysis. In this lesson the chip encrypts messages with AES-128
and a key that the attack does not know, and we find all 16 bytes of the key, one byte at a time.

In the SPA lesson, the instructions that the chip ran showed the password. Our AES code runs the
same instructions for every key and every message, so they show nothing. But the key changes the
data that the chip moves, and the data changes the chip's current a little: too little to see the
key in one capture. So we take many captures, each of a different random message, and look for the
key that explains how the current goes up and down from one capture to the next. With the same
message every time, the data would never change. The attack goes like this:

1. Send the chip a few hundred random messages, and capture its current while it encrypts each one.
2. On the PC, take one byte of the key. It has only 256 possible values: guess one. The chip never
   sees the guess.
3. With that guess, work out one byte that the chip would have handled for each message, and count
   its 1 bits. More 1 bits should take more current.
4. Compare those counts with the captures. The better the two go up and down together, or always
   opposite ways, the better the score of the guess. The score is the size of the correlation, r,
   without its sign.
5. Score the other 255 guesses on the same captures. The guess with the best score is the key byte.
6. Do the same for the other 15 bytes, still on the same captures, and check the whole key with one
   message and its ciphertext.

Eric Brier, Christophe Clavier and Francis Olivier described CPA in 2004 [7], and compared it with
the Differential Power Analysis (DPA) of Kocher, Jaffe and Jun [6].

### AES in a few lines

AES-128 [22] is the Advanced Encryption Standard with a key of 16 bytes, 128 bits. It turns a
message of 16 bytes, the plaintext, into a ciphertext of 16 bytes. To predict a byte that the chip
handles, the attack needs only the first two steps, which work on one byte at a time:

1. AddRoundKey XORs each byte of the plaintext with the byte of the key in the same place. XOR
   (exclusive or) compares two bytes bit by bit: a bit of the result is 1 where the two bits differ.
2. SubBytes replaces each of the 16 results with its entry in a table of 256 bytes, the S-box. The
   table is the same in every AES and the standard prints it, so the attacker has it too.

We count the bytes from 0, so byte 0 is the first one. Say that it is 0x4a in the plaintext and 0x64
in the key:

```
plaintext byte   0x4a   0100 1010
key byte         0x64   0110 0100
XOR              0x2e   0010 1110   a 1 where the two bits above differ
S-box entry      0x31   0011 0001   entry 0x2e of the table: three 1 bits
```

To write a byte in bits, take its two hexadecimal digits one at a time. The four bits of a digit are
worth 8, 4, 2 and 1: 6 is 4 + 2, so 0110, and the digit a, which is 10, is 8 + 2, so 1010. The table
is in [aes128.c](firmware/aes/aes128.c), 16 entries to a line. The two digits of 0x2e say where its
entry is: in line 2 of the table, at place 14 (e), both counted from 0. There you read 0x31. The
attack counts the 1 bits of that entry, the S-box result of byte 0. For any plaintext and any key,
it is:

```
Sbox(plaintext[0] XOR key[0])
```

`plaintext[0]` and `key[0]` are byte 0 of the plaintext and of the key, and `Sbox(x)` is entry x of
the table. So this value depends on one byte of the plaintext and one byte of the key. We send the
plaintext, so we know it. The key byte has only 256 possible values, so we can try them all, and
then do the same with the next key byte: 16 × 256 = 4,096 guesses for the whole key. Without the
chip's current we could check only whole keys, and there are 2^128 of them (128 twos multiplied
together), a number with 39 digits: far too many to try.

In the drawing, follow one byte from left to right. The gray lane is the chip and the blue one is
the PC:

![One byte of the message through XOR and the S-box, in the chip and in the PC](docs/img/concept_guess.png)

Both lanes start from the same byte of the message. The chip uses the real key byte, and its current
follows the 1 bits of the result. The PC uses a guess, here 0x00, and counts the 1 bits that the
guess gives: five, where the chip has three. A right guess gives the chip's number in every capture.
A wrong one gives it only now and then, by chance.

The steps after SubBytes move and mix the bytes. The attack does not work them out, but in steps 3
and 4 the chip handles the same S-box results again, so the figures below name those two:

3. ShiftRows sees the 16 bytes as a grid of 4 rows and 4 columns, filled one column at a time: bytes
   0 to 3 make the first column, bytes 4 to 7 the second, and so on. The first row stays where it
   is. The second moves one place to the left, the third two and the fourth three, and a byte that
   goes out on the left comes back in on the right.
4. MixColumns mixes the four bytes of each column.
5. AddRoundKey XORs in a round key, 16 bytes that AES makes from the key for each round.

Steps 2 to 5 are round 1. AES-128 does 10 such rounds, and the last one leaves out MixColumns.

### The firmware

[firmware/aes/](firmware/aes/) has our own AES-128 in C, [aes128.c](firmware/aes/aes128.c), written
to be read, and the program around it, [aes.c](firmware/aes/aes.c). It prints `aes` once, then
`pt: `. Send it a line of 32 hexadecimal digits, the 16 bytes of a plaintext, and it answers with
the ciphertext, also in 32 hexadecimal digits; it skips an empty line, and answers `ERR` to any
other line. Just before it encrypts, it raises PC0 for 2.25 µs, the trigger, as the password
firmware does. All the times in this lesson are for the 8 MHz build, made with avr-gcc 14.3.0.

Its S-box is the standard's table, its steps follow sections 5.1 and 5.2 of the standard [22], and
it computes MixColumns the way the AES proposal shows for 8-bit processors [23]. We checked it
against NIST's 284 known answer tests for AES-128 [24] (inputs whose right outputs NIST publishes),
the example in Appendix B of the standard and, with 100,000 random keys and plaintexts, another AES
library, PyCryptodome [25]: every answer was right. We also ran the .hex files in a cycle simulator
of ours, not in this repository, which executes the chip's instructions and counts every tick: 200
random plaintexts each, every ciphertext right, and every encryption of the 8 MHz build took the
same 5,648 ticks from the trigger to the first byte of the answer.

The key built into the firmware is `dr3gcl4-40c3-key`: 16 characters, so 16 bytes. The attack does
not know it. Every CPA run in this README was on this one key.

### One capture of the encryption

![One capture of the encryption](docs/img/probe_cpa_1_one_capture.png)

The oscilloscope records 70 µs, from 5 µs before the trigger to 65 µs after it: 17,500 samples, one
every 4 ns. The whole encryption takes about 0.7 ms, but the attack only needs its start. The cycle
simulator tells when each step runs: AddRoundKey reads the 16 key bytes from 7.75 µs to 28.6 µs, and
SubBytes looks up the 16 bytes from 31 µs to 43.25 µs, one byte after another. The lower panel shows
the lookups of bytes 0 to 5. The capture is one of the 3,000 used below, the median one by its
noise, drawn as cpa.py uses it with `--low-pass`: lined up with the first one and through both
filters.

One capture does not show which value the chip looked up. We need many captures, and a way to
compare them with our guesses.

### The power follows the data

Inside the chip, each bit travels as the voltage on a tiny wire, and changing that voltage takes a
little current. In the simplest model, each 1 bit the chip moves takes a little more current than a
0, so the current follows the number of 1 bits in a byte, its Hamming weight: 0 for 0x00, 3 for the
0x31 of "AES in a few lines" and 8 for 0xFF. Brier, Clavier and Olivier count the bits that change
when a new value takes the place of an earlier one, the Hamming distance. When the earlier value is
0, that is the same as counting the 1 bits [7]. Our attack counts the 1 bits, and the figure below
shows that this works on our chip.

![The power follows the data](docs/img/probe_cpa_2_power_follows_data.png)

Here we cheat once, to show the idea. We know the key, so for each of 3,000 captures we work out
byte 0's S-box result and count its 1 bits. Each dot is one capture: its count of 1 bits, and the
value of its trace at 31.54 µs, where the traces follow the counts best, about four ticks after the
chip looks up byte 0. Inside a column, left and right mean nothing: the dots are spread sideways
only so that they do not hide one another. The red line joins the average of each column: each 1 bit
makes the dip about 1.4 mV deeper. More current pulls T.VCC down, so more 1 bits make a deeper dip.
Most captures land in the middle columns: of the 256 values of a byte, 70 have four 1 bits, and only
one has none.

Around the average of their column, the dots spread with a standard deviation of 2.8 mV, about twice
the difference one bit makes. Part of that spread is noise, and part is other data: at that moment
the chip already works on byte 1 too, which also changes from one capture to the next. That is why
one gray dot cannot tell you the bits. Many captures can: each red dot is the average of one column,
and in an average most of the spread cancels out, as the noise does in the SPA lesson (see "Noise,
and why we average"), while the step of about 1.4 mV for each bit stays. The attack cannot average
all its captures as the SPA did, because each capture has its own plaintext, and that average would
wash out the data too. It keeps every capture and compares them with its guesses.

### Guess, predict, compare

The attack does not know the key, so it guesses. The guesses stay in the PC. In the SPA lesson each
candidate was an attempt that we sent to the chip. Here the chip only encrypts our messages with its
own key, and cpa.py tries the 256 guesses on the captures it already has.

For a guess of key byte 0, cpa.py predicts one number for each capture: the 1 bits of
Sbox(plaintext[0] XOR guess). Here are the predictions of two guesses for five of the 256 values of
`plaintext[0]`, which we picked for their easy numbers and because they show the difference between
the two guesses well. The last column is measured. For each value we took the captures of the figure
above with that byte, 10 to 17 of them, and averaged their traces at 31.54 µs, rounded to 1 mV.

| plaintext[0] | Guess 0x64, the right one | Guess 0x00, a wrong one | Trace |
|---|---|---|---|
| 0x6d | Sbox(0x09) = 0x01, one 1 bit | Sbox(0x6d) = 0x3c, four | -21 mV |
| 0x4a | Sbox(0x2e) = 0x31, three | Sbox(0x4a) = 0xd6, five | -24 mV |
| 0x72 | Sbox(0x16) = 0x47, four | Sbox(0x72) = 0x40, one | -23 mV |
| 0x21 | Sbox(0x45) = 0x6e, five | Sbox(0x21) = 0xfd, seven | -25 mV |
| 0x68 | Sbox(0x0c) = 0xfe, seven | Sbox(0x68) = 0x45, three | -27 mV |

Read down the right guess: 1, 3, 4, 5, 7. As the count grows, the trace goes lower, with one small
step back. Read down the wrong one: 4, 5, 1, 7, 3. The trace does not follow it.

For one guess and one moment of the capture, the attack makes two lists, with one number for each
capture: what the guess predicts for that capture, and the value of its trace at that moment. Drawn
as dots, the right guess gives the figure above. Here are the same 3,000 captures twice. Each dot
keeps its height, and only its column changes: it goes where the guess predicts. The vertical scale
goes only from -36 to -12 mV here, so every slope looks steeper than in the figure above.

![The averages of the right guess go down step by step, and those of a wrong guess much less](docs/img/probe_cpa_2b_two_guesses.png)

Look at the red lines. With the right guess, in the left panel, the averages go down step by step,
about 1.4 mV for each 1 bit. With the wrong guess, in the other panel, each column gets a mixture of
all the captures, and the red line comes out much flatter: about 0.3 mV for each 1 bit. The r in the
titles says how well the dots follow the guess, and the next paragraph explains it.

The correlation coefficient, r, turns each drawing into one number, which says how well the two
lists go up and down together:

- r is 1 when the dots lie on a straight line that goes up.
- r is -1 when they lie on a straight line that goes down.
- r is near 0 when the two lists have nothing to do with each other.

For the 3,000 captures at 31.54 µs, r is -0.59 with the right guess, far from 0, and -0.11 with
0x00, close to 0. Brier, Clavier and Olivier call r the correlation factor [7]; it is better known
as Pearson's correlation coefficient. The attack does not know when the chip handles byte 0, so
cpa.py works out r at every one of the 17,500 samples, for each of the 256 guesses.

<details>
<summary>r worked out by hand, on the five rows of the table</summary>

Write each number as its distance from the average of its column, with a plus above the average and
a minus below it. The averages are -24 mV for the trace and 4 for each guess, so in the first row
-21 mV becomes +3 and the count 1 becomes -3. Then multiply, row by row, the distance of the trace
and the distance of the guess: equal signs give a plus, and different signs a minus. That is the
product to the right of each guess:

| plaintext[0] | Trace | Guess 0x64 | Product | Guess 0x00 | Product |
|---|---|---|---|---|---|
| 0x6d | +3 | -3 | -9 | 0 | 0 |
| 0x4a | 0 | -1 | 0 | +1 | 0 |
| 0x72 | +1 | 0 | 0 | -3 | -3 |
| 0x21 | -1 | +1 | -1 | +3 | -3 |
| 0x68 | -3 | +3 | -9 | -1 | +3 |
| Sum | | | -19 | | -3 |

When two lists go up and down together, or always opposite ways, most products have the same sign
and pile up. When the lists have nothing to do with each other, some products are positive and some
negative, and most of them cancel out.

Then divide each sum of products by the size of the distances, so that r stays between -1 and 1.
Square the distances of each list and add them up: 9 + 0 + 1 + 1 + 9 = 20 for the trace, and 20 for
each guess too. For each guess, multiply its 20 by the 20 of the trace, 20 × 20 = 400, and take the
square root, 20:

```
guess 0x64:  r = -19 / 20 = -0.95
guess 0x00:  r =  -3 / 20 = -0.15
```

As a formula, p is the distance of each prediction from the average prediction, counted in 1 bits,
and t the distance of each trace value from its average, in mV. sum() adds up over all the captures.
The units cancel out, so r has none:

```
r = sum(p × t) / √(sum(p × p) × sum(t × t))
```

Each row here is an average of 10 to 17 captures, with most of the noise gone, and we picked the
five rows. The 3,000 single captures carry all their noise, so with them the right guess reaches
-0.59.

</details>

![The correlation of each guess](docs/img/probe_cpa_3_correlation.png)

Each line is one guess: red for the right one, gray for the other 255. Each point of a line is the r
of that guess at that moment, worked out from all 3,000 captures.

The right guess, 0x64 (the letter "d"), reaches -0.59 at 31.54 µs. This is no percentage: it does
not mean 59 % sure. The noise and the other bytes keep even the right guess away from -1, and what
counts is how far it stands from the wrong guesses. Its r is negative because more 1 bits make a
deeper dip, as in "The power follows the data". Near 50 µs, while MixColumns works on the column of
four bytes that holds byte 0, it swings from -0.54 to +0.29. The sign changes from one moment to the
next, so cpa.py uses the size of r without its sign, |r|. The attack then works for a signal that
goes up and for one that goes down.

The 255 wrong guesses stay within about 0.2 of zero. They are not at zero, for three reasons:

- Chance. With few captures, two lists that have nothing to do with each other can look alike by
  luck: with only two captures, the two dots always lie on a straight line. The more captures, the
  less luck can do. With the 300 captures of the run in "Run the CPA yourself", the best wrong guess
  of byte 0 reached 0.28. With the 3,000 here, luck gives less than 0.1: it is the gray band that
  runs along the whole figure.
- Other values in the chip. From 7.5 µs to 9.5 µs the chip works on the plaintext byte and on its
  XOR with the key byte, and some wrong guesses predict numbers a little like those. Near 31.2 µs
  and 31.4 µs the chip uses that XOR again, to find the place in the S-box, and the best wrong
  guess, 0xC3, peaks there, at 0.19.
- The right value itself. At 31.5 µs and near 50 µs, where the right guess peaks, some wrong guesses
  predict numbers a little like the right ones ("Why after the S-box").

### The right guess stands out

![The largest |r| of each guess](docs/img/probe_cpa_4_guesses.png)

For each guess, cpa.py keeps the largest |r| anywhere in the capture, and picks the guess with the
largest of all. For byte 0 it picks 0x64, at 0.59; the best wrong guess, 0xC3, reaches 0.19.

### Why after the S-box

The attack could also predict the byte that goes into the S-box, the XOR, and that byte leaks even
more: the 1 bits of plaintext[0] XOR key[0] reach |r| = 0.840 at 8.54 µs. But for that value the
guess with every bit flipped, 0x9B, predicts exactly 8 minus the right count, so its |r| is exactly
the same, 0.840, and the attack cannot tell the two apart. A guess one bit away from the right one
predicts counts that differ by just 1, and reaches 0.57 to 0.65. Guesses further from the right one
can reach more, at other moments: in these captures 0x55 reaches 0.842 at 9.16 µs, as much as the
right one ("The CPA through the pickup" says where we think it comes from). The S-box scrambles its
input: flip one bit of the input and, on average, about 4 of the 8 bits of the output change. So the
predictions of a wrong guess hardly resemble the right ones: for any key, their correlation with the
right ones is between -0.23 and +0.19.

### Every byte has its moment

cpa.py does the same for each of the 16 key bytes: plaintext byte 1 for key byte 1, and so on.

![When each byte leaks](docs/img/probe_cpa_5_each_byte.png)

Each row is the correlation of the right guess of one byte. Each row has its own vertical scale, so
that its peak fills the row: the number next to it is its real peak, from 0.30 for bytes 1 and 6 to
0.74 for byte 15, so the rows' heights cannot be compared. The marks come from the cycle simulator:
when the chip looks up the byte in the S-box, when it stores the result in memory, and when
MixColumns reads it again. Bytes 0, 4, 8 and 12 stay where they are in ShiftRows, so the chip stores
them right after the lookup. It keeps the others in its registers until it stores them in their new
places, from 43.5 µs to 46.25 µs. Bytes 1, 6, 11 and 12 end up in the last column, which MixColumns
reads at about 71 µs, after the capture ends, so their rows have no triangle. Six bytes peak within
0.3 µs after a mark. The others peak later, up to 6.5 µs after the last mark before their peak: the
simulator marks only the loads and stores, and most of these bytes peak while MixColumns works on
their new column, or right after it loads other bytes into the registers that held them. Bytes 1 and
6 peak when no instruction reads or writes their value. We think the chip puts them on its wires
anyway. Its registers go in pairs, and in our captures a register can leak while the chip uses the
other one of its pair (byte 6), as Papagiannopoulos and Veshchikov measured on an ATmega163 [26]. It
can also leak around an instruction whose code happens to hold the register's number (byte 1).
cpa.py takes whichever moment leaks most. That is why the capture goes on to 65 µs: cut at 44 µs,
right after the lookups, the same captures gave no key, even all 3,000 of them, with four bytes
still wrong.

Bytes 1 and 6 leak least: with all 3,000 captures, the right guess of each reaches 0.30, and the
best wrong guess 0.18.

### How many captures

In the two sets of 3,000 captures below, taken on our board one evening, with cpa.py's alignment and
both filters, the whole key took from 200 to 600 captures, depending on luck and on the noise. After
every 50 new captures, cpa.py runs the attack on all the captures so far. It stops as soon as the
key it found encrypts the first plaintext to the ciphertext the chip sent: if that works, the key is
right, and nobody had to know it in advance.

![How many captures it takes](docs/img/probe_cpa_6_how_many.png)

Part of that luck is which captures come first. So we ran cpa.py's attack on each of the two sets 20
times, each time with the captures in a new random order, lined up and filtered as cpa.py does, with
`--low-pass` and without it. Each line of the figure is the average, over the 20 orders, of how many
key bytes were right: it reaches 16 only when every order has the whole key. Most bytes come out
quickly: with 100 captures, on average 11.0 of the 16 were right with `--low-pass`, and 8.8 without
it.

With `--low-pass`, cpa.py needed a median of 300 captures for the whole key in the first set, from
200 to 600 depending on the order, and 300 in the second, from 200 to 500. Without it, the medians
were 400 and 375, from 300 to 500 and from 250 to 550. The 20 orders shuffle the same 3,000
captures, so they share that set's noise: a new run brings new noise, and can need more captures
than any of them. The run of "Run the CPA yourself", with `--low-pass`, found the key with 300
traces, and the same command without it, run right after, with 400 ("What the probe sees"). "The
setups side by side" compares the CPA eight ways on another of our boards.

### The place of the right guess

To follow an attack while the captures add up, sort the 256 guesses of a key byte by their largest
|r|, from the largest down, and find the place of the right one, counted from 0: the number of
guesses ahead of it. ChipWhisperer's analyzer calls that place the partial guessing entropy, PGE,
partial because it looks at one byte, a part of the key, and we count it the same way [4]. Its name
comes from the guessing entropy, the average number of guesses it takes to find a value, which J. L.
Massey studied in 1994 [27]. Standaert, Malkin and Yung use it to rate side-channel attacks: the
average number of key candidates still to try after an attack [28]. A PGE of 0 means the guess with
the largest |r| is the right one, and that is when a byte counts as right in the figure above. Only
someone who knows the key can work it out, so it is for studying an attack: cpa.py does not know the
key, and checks the whole key with a plaintext and its ciphertext instead.

![The place of the right guess](docs/img/probe_cpa_7_pge.png)

The figure follows the 16 key bytes in the first set, with the captures in the order they were
taken, with `--low-pass` on the left and without it on the right. We worked the places out every 10
captures up to 100, every 25 up to 200 and every 50 up to 1,000. With 10 captures, the right guesses
are anywhere in the list: their places average 130 with `--low-pass` and 98 without it, against the
127.5 that random guesses would average (halfway between places 0 and 255). With few captures, a
place jumps around by chance, then the places fall. With `--low-pass`, bytes 1 and 2 are the last to
settle at 0: byte 1 first reaches 0 at 100 captures, slips back more than once, as far as place 6 at
175, and is at 0 from 300 on, as byte 2 is. Without it, byte 9 is the last: still at place 155 at
200 captures, it is at place 1 at 300 and place 2 at 350, too little to see in the figure, and at 0
from 400 on.

### Run the CPA yourself

With the bench of "With only an oscilloscope", load the AES firmware, then run cpa.py.

#### Load the AES firmware

The two builds are ready in [firmware/aes/](firmware/aes/), with the key `dr3gcl4-40c3-key`:
`aes_8mhz.hex` and `aes_16mhz.hex`, for the same boards as the password builds. As with the password
firmware, they also hold AVR-LibC's start-up and watchdog code, under its own license. With
optiboot, the probes can stay on the board, as ours did. From the `rfsnitch` folder, with your port
in place of COM5:

```
avrdude -c arduino -P COM5 -b 57600 -p m328p -D -U flash:w:firmware\aes\aes_8mhz.hex:i
```

On Linux and macOS, write the file as `firmware/aes/aes_8mhz.hex`. When it works, avrdude ends with
`2260 bytes of flash verified` and `Avrdude done.  Thank you.`. If it ends in another way, look for
its message in "Load the firmware". On an Arduino UNO, load `aes_16mhz.hex` at 115200 baud instead.
We have run that build on a Notduino at 16 MHz and 5 V.

<details>
<summary>Only if your chip has no bootloader: load the firmware with the USBasp.</summary>

Use the USBasp as "Load the firmware" says, from `firmware\aes` and with `aes_8mhz.hex` in place of
`password_8mhz.hex`: the command writes the fuses and erases the whole flash too, with the
bootloader if there is one.

</details>

<details>
<summary>Only if you want another key: build the .hex files yourself.</summary>

To build the .hex files yourself, you need avr-gcc 8 or newer and AVR-LibC [17]; "Load the firmware"
says how to install them. In `firmware/aes/`, `make` writes both .hex files again, and
`make KEY=abcdefghij012345` builds them with another key, of 16 characters from `a` to `z`, `0` to
`9` and `-`. Without make, run these four lines there one at a time, with your key in place of
`dr3gcl4-40c3-key`, and stop at the first error:

```
avr-gcc -mmcu=atmega328p -O2 -Wall -Wextra -std=gnu11 -DKEY=dr3gcl4-40c3-key -DF_CPU=8000000UL -o aes_8mhz.elf aes.c aes128.c
avr-objcopy -O ihex -R .eeprom aes_8mhz.elf aes_8mhz.hex
avr-gcc -mmcu=atmega328p -O2 -Wall -Wextra -std=gnu11 -DKEY=dr3gcl4-40c3-key -DF_CPU=16000000UL -o aes_16mhz.elf aes.c aes128.c
avr-objcopy -O ihex -R .eeprom aes_16mhz.elf aes_16mhz.hex
```

</details>

The chip talks at 38400 baud, 8N1. Check it as in "Check the chip". With DTR wired straight, open
miniterm with `--dtr 0`. Opening the port may restart the chip, and then `aes` and `pt: ` show about
2 s later; otherwise nothing shows. Wait 2 s, then type 32 zeros and press Enter (nothing shows
while you type). With the key above, the chip answers `b55522f3dd5d9d20324cd8b80f508af8`, the
ciphertext, then `pt: `. Backspace does not erase. It reaches the chip as one more character, and
the chip answers `ERR`. With a 100 nF capacitor on DTR, open miniterm without `--dtr 0`: the chip
prints `aes` and then `pt: ` about 2 s after the port opens; wait for `pt: `. Close miniterm before
you run cpa.py.

#### Run the attack

From the `rfsnitch` folder, with your port in place of COM5:

```
venv\Scripts\python cpa.py --port COM5 --probe --low-pass --traces 10000 --every 100
```

cpa.py calls each capture a trace. After every 100 traces it runs the attack and prints a line with
the key that it found. `does not check out` means that this key is still wrong: the first attacks
have too few traces, so let it run. `checks out` means that the key is right, and cpa.py stops. This
is a real run on our board, the bench of the photo at the start of "With only an oscilloscope":

```
scope: Siglent Technologies SDS1202X-E over USB (USB0::62701::60986::<serial number>::0::INSTR)
auto offset, probe at +0 V: -0.104 to +0.048 V (-0.088 to +0.032 V at 0.05 and 99.95 %), the larger peaks negative, 1.7 times the others
auto offset: +0.02 V, the window -0.520 to +0.476 V
100 traces: 64c6d767636c692d340263332dc56579 does not check out, 17 s
200 traces: 64723367636c342d345b63332d6b6579 does not check out, 33 s
300 traces: 64723367636c342d343063332d6b6579 checks out, 50 s
byte  guess  peak |r|  best wrong  at (us)
   0     64     0.641       0.284    50.05
   1     72     0.368       0.285    41.07
   2     33     0.389       0.279    64.68
   3     67     0.447       0.307    56.53
   4     63     0.578       0.349    34.80
   5     6c     0.468       0.334    49.92
   6     34     0.367       0.293    36.80
   7     2d     0.518       0.298    47.17
   8     34     0.715       0.283    38.04
   9     30     0.335       0.272    56.02
  10     63     0.751       0.309    51.54
  11     33     0.504       0.290    47.04
  12     2d     0.788       0.315    41.29
  13     6b     0.335       0.302    44.19
  14     65     0.764       0.335    59.68
  15     79     0.791       0.285    46.54
key: 64723367636c342d343063332d6b6579
key as text: dr3gcl4-40c3-key
found with 300 traces in 50 s
alignment: the captures moved up to 7.31 ns, with a standard deviation of 2.58 ns
```

#### What cpa.py prints

The first three lines read like spa.py's ("What spa.py prints"). Each line that starts with a number
of traces is one attack. Its key is 16 pairs of hexadecimal digits, byte 0 first, and it checks out
when it encrypts the first plaintext to the ciphertext that the chip sent. Compare the three keys
and you can watch the real one come out: with 100 traces 11 of its 16 pairs are right, with 200 all
but byte 9, the tenth pair (`5b` in place of `30`), and with 300 all of them. A pair that stays the
same from one line to the next is probably right, so you can follow this without knowing the key.
The bytes are the characters of `dr3gcl4-40c3-key`: 0x64 is "d", 0x72 is "r", and so on.

The table gives, for each byte of the key, the guess, its largest |r|, the largest |r| of the 255
other guesses, and when the guess's peak came, in µs after the trigger. Look at the gap between
`peak |r|` and `best wrong`: the wider it is, the surer the byte. Byte 15 is clear, with 0.791 and
0.285. Byte 13 is the closest, with 0.335 and 0.302, and with 100 traces it was still wrong. If
cpa.py runs out of traces before it has the key, it prints the table all the same: doubt the bytes
with a narrow gap first. With 300 traces, chance gives the wrong guesses more correlation than with
3,000: the best wrong guess of each byte reached 0.27 to 0.35 here. Byte 0 peaked at 50.05 µs, while
MixColumns works on its column; with the 3,000 captures of "Guess, predict, compare" it peaked at
31.54 µs.

The last line says how far cpa.py moved the captures to line them up: up to 7.31 ns, where our SPA
run printed 1.38 ns. That is normal for the CPA, and no sign of a loose trigger probe. The runs of
"What the probe sees" and "The CPA through the pickup" printed 9.07 ns and 9.34 ns, and found the
key too. Part of it comes from the samples, which are 4 ns apart here and 2 ns apart in the SPA. We
have not measured where the rest comes from.

#### How often cpa.py attacks, and how many traces it takes

`--every 100` runs the attack every 100 traces in place of 50: each attack takes all the traces so
far, so fewer attacks save time, and the run prints half the lines. It also means that the run above
checked the key only at 100, 200 and 300 traces: the same captures, attacked every 50, gave the key
with 250.

`--traces 10000` lets cpa.py take up to 10,000 traces: if it has no key by then, it stops and says
so. Without the option it stops at 1,000, which can be too few on a noisier bench. On another board
of ours, with the probe's long ground clip, it needed 1,500 traces without `--low-pass` and 400 with
it, one run each ("A second board, with only C1 on its supply"). One of our runs without
`--low-pass` found the key with 3,400 traces in 661 s ("Noise on purpose: the LED"). We have not
timed a run that goes to 10,000 traces, and with `--low-pass` ours stopped far earlier. A run to
10,000 traces needs about 2 GB of memory near its end: each trace is 17,500 samples of 4 bytes, so
10,000 of them take 0.7 GB, and cpa.py holds three copies of them during each attack.

#### If cpa.py does not find the key

Check the same things as for spa.py ("If spa.py does not find the password"): the probe's switch at
10X, the hook on the metal of T.VCC, `--low-pass`, and the warning of `a larger volts per division`,
which cpa.py gives too. "Setup problems we met" has more of what went wrong on our bench.

#### What cpa.py does, and its options

cpa.py does all the steps of this attack:

1. It finds the oscilloscope, resets the chip and waits for its `aes` line.
2. It sets up the oscilloscope: with `--probe`, channel 1 in AC coupling, the probe at 10X and 0.1 V
   per division, 20 MHz bandwidth limit, 5 µs per division and a memory depth of 14,000 points. The
   SDS1202X-E then samples at 250 MSa/s over its 14 divisions, 70 µs, and keeps 17,500 samples, more
   than the 14,000 asked for, as its screen shows (`Curr 17.5kpts`), from 5 µs before the trigger to
   65 µs after it. The trigger is on EXT, rising, at 0.15 V. It centers the offset on a few captures
   of the target.
3. It sends a new random plaintext for each capture, and keeps the trace with its plaintext and the
   chip's ciphertext. It lines up each capture with the first one and filters it, with the low-pass
   filter too when `--low-pass` asks for it.
4. Every 50 captures, or every N with `--every N`, it runs the attack on all the captures so far,
   and stops as soon as the key checks out, or at 1,000 captures, or at N with `--traces N`.

`--raw` leaves out the alignment and the high-pass filter, and `--low-pass` adds the low-pass
filter; both filters are in "The filter" in the SPA lesson, and cpa.py stops with a message if you
give `--raw` and `--low-pass` together. `--save FILE` keeps the traces as cpa.py attacked them in a
new NumPy file, and adds `.npz` to a name without it. `--load FILE` runs the attack again on such a
file, with no oscilloscope or chip; it refuses `--low-pass`, since the file holds its traces
filtered as in the run that saved them. Ctrl+C stops a run before its next capture, so cpa.py may
finish an attack first. `venv\Scripts\python cpa.py --help` lists the others.

## How to stop these attacks

AES is not broken: its messages and answers alone do not give the key away. The chip did, because it
let us see its current while it worked on each byte of the key. Our firmware does nothing against
that, on purpose. What follows is what a designer can change. The ideas come from section 6 of [9],
and a copy of that paper is in [stuff/](stuff/). We have not tried them on our bench: the closest we
came is noise on the supply, from outside the chip ("Noise on purpose: the LED").

For the password, look at every character, always, and decide at the end:

```c
static uint8_t password_ok(void)
{
    uint8_t diff = 0;

    for (uint8_t n = 0; n < sizeof(password); n++)
        diff |= attempt[n] ^ password[n];
    return diff == 0;
}
```

`^` is XOR in C: it gives 0 only when the two characters are the same. `|=` keeps in `diff` every
1 bit that turns up, so `diff` stays 0 only if all the characters were the same. Now a right and a
wrong character take the same path, and spa.py has no extra round to find. The current still follows
the characters a little, as in the CPA lesson, so do the next thing too.

Limit the attempts. spa.py needs at least 271 of them for our password. A chip that locks itself
after ten wrong ones stops it. It has to add each attempt to a count before the check, in memory
that keeps the count with the power off. If it counts after the check, the attacker cuts the power
in between, and the attempt never counts [9]. Only a right password sets the count back to 0.

For the AES key:

- Use each key for few messages. In "How many captures" the attack took 200 to 600 captures of one
  key, and through our pickup one run took 100. Change the key long before that.
- Mix each byte of the key, and each result that comes from it, with a random byte, a new one every
  time. The chip then works on the mixed byte and on the random byte separately until the end.
  Neither of the two alone follows the secret. This is called masking. An attack has to combine the
  two, and that can take many more captures.
- Wait a random time between steps, or work on the 16 bytes in a random order. Each byte then leaks
  at another moment in each capture, and the attack needs more captures.
- Make the leak smaller or the noise larger. With half the signal in the same noise, the attack
  takes about four times the captures. A capacitor from the chip's VCC pin to GND makes the leak
  smaller ("The board"), but whoever has the board open can take it off.

The last three only make the attack longer, and they work better together than alone [9]. To test a
device of your own, attack it as the lessons do and count the captures. If the key does not come
out, the chip may still leak: cpa.py does not combine the two bytes of masking, and other attacks do
[9].

## You have done both lessons

You have taken a password and an AES key out of a chip. The two lessons end here, and the rest is
optional. Pick what you like:

- [The pickup: a transformer and a capacitor](#the-pickup-a-transformer-and-a-capacitor) is the
  transformer of our talk, with both attacks through it. The boards that it calls our third and our
  fourth are other Notduinos of ours: C1 is the only capacitor on their supply after R5, and at R1
  they have a 10 Ω shunt or our pickup.
- [What to buy first](#what-to-buy-first) says what to measure with after the probe.
- [Experiments with the probe](#experiments-with-the-probe) shows where the noise comes from and how
  to lower it, and [The parasite radio](#the-parasite-radio) plays the music station in that noise.
- [At 16 MHz and 5 V, as on an Arduino UNO](#at-16-mhz-and-5-v-as-on-an-arduino-uno) and
  [A differential probe: NewAE's CW501](#a-differential-probe-newaes-cw501) run the same attacks at
  a faster clock, and with a probe made for the job.
- [To do: real targets](#to-do-real-targets) is about boards that were not built to be measured.

## Experiments with the probe

The lessons worked, but the probe's captures were noisy. This part asks where the noise comes from
and how to get less of it. You can skip it the first time: read how we number our boards, just after
the table, and go on to "The pickup: a transformer and a capacitor". Come back when your runs take
too many captures.

| Section | What it asks | What it needs besides the lessons' bench | What came out |
|---|---|---|---|
| "What the probe sees" | How much of a capture is noise, and what is that noise? | Nothing | The signal was about 22 times the noise, and most of that noise is FM radio and the oscilloscope's own |
| "Along the supply" | Where does the chip's current show? | A loop soldered at T.+3.3V | After the shunt: 75 mV there, and 7 mV or less before it |
| "A second board, with only C1 on its supply" | Which board did the next two sections use? | A second Notduino, without C2 to C7 | Both attacks worked. The night of those runs, it picked up more radio than the first board had |
| "Noise on purpose: the LED" | Does noise on the supply slow the attacks? | That board, a red LED and a Bus Pirate 6 [29], a USB tool whose pins you set by typing commands | On this board it seems so, a little: with `--low-pass`, 766 captures with the LED blinking and 581 with it off, one run each. On our fourth board the LED slowed some ways of measuring much more ("The setups side by side") |
| "Less noise: a ground spring or a coax cable" | How does the radio get in, and how do we keep it out? | The probe's ground spring, or a coax cable and a jumper | Through the loop of the ground lead, we think. On the second board, with the spring or the cable, every spa.py run took 271 captures, the fewest it can |
| "The parasite radio" | Can we hear that radio? | Nothing | Yes |

The sizes of the noise in mV are our own measurements: the programs here do not print them. On your
bench, the number of captures that spa.py takes gives you an idea of how noisy it is, but luck moves
it too. We ran most attacks both without `--low-pass` and with it, to see what the option changes.
Most runs use the password firmware: load it back as "Load the firmware" says.

From here on, our Notduinos go by number. Our first board is the board of the lessons. Our second
board has R1 of 51 Ω too, but C2 to C7 left out, so only C1 sits on its supply after R5 ("A second
board, with only C1 on its supply"). Our third board has C2 to C7 left out too and a 10 Ω shunt
soldered at R1; some of our older photos show it with receptacles there. Our fourth board has
receptacles at R1, R5, C1 to C9 and the crystal, and an ATmega328P we bought new. Like the second
board it has only C1 on its supply after R5. All its capacitors are C0G, a ceramic whose value
barely changes ("What the pickup needs"), and one of them, of 100 nF, sits under JP2 and joins T.VCC
to the SMA connectors, so a coax cable from X1 gets T.VCC's changes with no jumper on JP2. Our
pickup or a plug-in shunt goes in its R1 ("The pickup: a transformer and a capacitor"). On that
board the 10X probe's tip goes on JP2's pin 2, the chip's end of R1 and the same point as T.VCC,
because its T.VCC test point gave our probe a poor contact. The photos of an earlier pickup in
"Build the pickup" show one more Notduino of ours, with a 10 Ω shunt at R1.

### What the probe sees

One of the runs of "Run the SPA yourself" on our first board, without `--low-pass`, printed this:

```
scope: Siglent Technologies SDS1202X-E over USB (USB0::62701::60986::<serial number>::0::INSTR)
auto offset, probe at +0 V: -0.080 to +0.056 V (-0.064 to +0.040 V at 0.05 and 99.95 %), the larger peaks negative, 1.9 times the others
auto offset: +0 V, the window -0.500 to +0.496 V
position 0: 'd' at 9.8 sigma and 7.6 on new captures, M = 1, 6 s
position 1: 'r' at 11.8 sigma and 12.0 on new captures, M = 1, 6 s
position 2: 'r' at 5.6 sigma and 0.5 on new captures, M = 1, 6 s
no character stands out at position 2: again with M = 2, 74 captures, about 11 s
position 2: '3' at 7.4 sigma and 7.4 on new captures, M = 2, 11 s
position 3: 'g' at 19.6 sigma and 17.2 on new captures, M = 2, 11 s
position 4: 'c' at 19.7 sigma and 20.3 on new captures, M = 2, 11 s
position 5: 'l' at 8.0 sigma and 8.1 on new captures, M = 2, 11 s
position 6: '4', and the target answered OK, M = 2, 11 s
password: dr3gcl4
503 captures in 74 s
alignment: the captures moved up to 2.10 ns, with a standard deviation of 0.60 ns
```

The password came out in 503 captures and 74 s, the quickest of the four runs without `--low-pass`
in "Run the SPA yourself"; the other three took 1,197 to 2,271. Through our pickup and its
amplifier, on our fourth board, spa.py took 271 captures and 40 s, the fewest it can take for this
password ("The SPA through the pickup"). In the run above, a wrong `r` led position 2 at 5.6 sigma,
but its sigma on new captures was only 0.5, so spa.py turned it down and tried the position again
with M = 2, the average of 2 captures per attempt; there the right `3` stood at 7.4 sigma. spa.py
keeps the M it reached, so the last four positions went at M = 2 from the start, 11 s each.
`--averages 2` starts at M = 2 from the first position.

![The first character through the probe, at 1 and 16 captures](docs/img/plain_2_first_character.png)

The figure is from captures of the first position taken a few minutes after the run, at M = 1 and at
M = 16. The gray band is the 35 wrong candidates drawn on top of each other, so it is wider than any
one of them. With one capture per attempt, the right `d` already stands a little above them: from
3.5 µs to 8 µs it moves up to 52 mV away from the reference, and the noise moves the wrong ones up
to 44 mV. With the average of 16 captures, the noise shrinks, and `d` stands out: up to 46 mV,
against 12 mV at most for the others.

The run above was made with `--save FILE`, which keeps its averages. Put through the low-pass filter
afterwards, with a script of ours that is not in this repository, they made four of the seven
characters stand out about twice as far, 18.8 to 43.4 sigma against 9.8 to 19.7, and left the other
three at 7.1 to 7.7 sigma, against 7.4, 8.0 and 8.2 (the run saves the last character's sigma but
does not print it).

Right after the run of "Run the CPA yourself", cpa.py without `--low-pass` found the key from 400
traces:

```
scope: Siglent Technologies SDS1202X-E over USB (USB0::62701::60986::<serial number>::0::INSTR)
auto offset, probe at +0 V: -0.108 to +0.064 V (-0.088 to +0.028 V at 0.05 and 99.95 %), the larger peaks negative, 1.9 times the others
auto offset: +0.02 V, the window -0.520 to +0.476 V
100 traces: 649d809a63860bc7347e63332d1f6579 does not check out, 17 s
200 traces: 64e9f9676358132d348063332d036579 does not check out, 33 s
300 traces: 64723367636c342d34dc63332d6b6579 does not check out, 49 s
400 traces: 64723367636c342d343063332d6b6579 checks out, 66 s
byte  guess  peak |r|  best wrong  at (us)
   0     64     0.616       0.277    31.53
   1     72     0.350       0.271    41.01
   2     33     0.318       0.272    64.64
   3     67     0.374       0.290    62.02
   4     63     0.674       0.296    34.53
   5     6c     0.371       0.260    43.56
   6     34     0.312       0.295    47.28
   7     2d     0.388       0.263    47.13
   8     34     0.609       0.293    38.02
   9     30     0.283       0.267    56.04
  10     63     0.601       0.278    51.52
  11     33     0.554       0.280    47.01
  12     2d     0.657       0.266    41.28
  13     6b     0.324       0.273    44.16
  14     65     0.607       0.300    59.64
  15     79     0.717       0.314    46.52
key: 64723367636c342d343063332d6b6579
key as text: dr3gcl4-40c3-key
found with 400 traces in 66 s
alignment: the captures moved up to 9.07 ns, with a standard deviation of 2.45 ns
```

Each key is 16 pairs of hexadecimal digits, byte 0 first. The key came out after 400 traces and
66 s, against 100 traces and 17 s through our pickup and its amplifier, on our fourth board ("The
CPA through the pickup"). Both are single runs, and the one through the pickup went quickly: over 20
random orders of larger sets of captures, the medians were 400 and 375 here ("How many captures")
and 150 to 250 there ("The setups side by side"). Here, after 400 traces, the right guesses peak at
|r| 0.283 to 0.717 and the best wrong ones reach 0.260 to 0.314; there, after 100, at 0.493 to 0.908
and 0.475 to 0.532: with fewer traces, chance gives every guess more |r|. Under more noise the same
leak correlates less, and the weaker the correlation, the more traces it takes for the right guess
to stand clear of the 255 wrong ones. Byte 9, the tenth pair, was the last to come right: at 400
traces its right guess peaks at 0.283, and its best wrong one at 0.267.

The run above was made with `--save FILE` too. Its 400 saved traces, put through the low-pass filter
afterwards with another script of ours (cpa.py's `--load` refuses `--low-pass`), gave the key from a
median of 250 traces over 10 random orders, against 375 without the low-pass filter, counted as "How
many captures" does. Without that filter, half of the orders needed all 400 traces, as many as the
file holds.

![The check of "0" through the probe and through the amplifier](docs/img/plain_1_probe_and_lna.png)

The top panel is the probe on T.VCC of our first board; the middle one, the same probe with its tip
on GND next to its own ground clip; the bottom one, our fourth board through our pickup and its
amplifier, which "The pickup: a transformer and a capacitor" explains later. All three are
captures of the same firmware checking the wrong password "0", drawn as they came: the top two from
the evening of the runs above, the bottom one from the runs of "The SPA through the pickup". Their
numbers cover the check, from 2.6 µs to 8 µs after the trigger, after spa.py's filter, with the
captures lined up with their average:

- The size. In the average of 64 captures, T.VCC moves about 75 mV from its lowest to its highest
  point. That is 7.5 mV at the oscilloscope's input, because a 10X probe divides by 10. Through the
  transformer and the amplifier, the oscilloscope sees about 1,400 mV.
- The noise. A typical capture, the median one, strays from the average by 3.4 mV rms through the
  probe, and by 18.8 mV through the amplifier. So the probe's signal was about 22 times its noise,
  and the amplifier's about 74 times. The SPA runs show it: the probe's run above reached 7.4 to
  19.7 sigma at M = 1 and 2, the amplifier's 34.4 to 55.1 at M = 1 ("The SPA through the pickup").
- Where the noise comes from. With its tip on GND, where there is nothing to measure, the probe
  still shows 3.6 mV rms in a typical capture, after the filter but before the alignment, against
  3.9 mV on T.VCC (3.4 mV once lined up). Split by frequency, on the captures as they came, a
  typical capture on T.VCC carries 3.54 mV rms above 20 MHz and 1.55 mV from 0.5 MHz to 20 MHz,
  and one with the tip on GND, 3.47 mV and 0.80 mV. About 2 mV of the fast part is the
  oscilloscope's own noise: it is spread about evenly up to 250 MHz, the highest frequency these
  captures can show, far above the 20 MHz limit. In the sets of this part at spa.py's 0.1 V a
  division with the LED off, it reads 2.0 mV to 2.2 mV, even with the probe off the board and its
  clip on its own tip. The 10X probe divides the chip's signal by 10 before the oscilloscope adds
  that noise, so at the probe tip it counts ten times. Most of the rest is radio from 80 MHz to
  110 MHz, around the FM radio band (87.5 MHz to 108 MHz in most countries): 2.83 mV there, on T.VCC
  and on GND alike. A station sits at 87.8 MHz: tuned there, parasite_radio.py played it from this
  probe right after the CPA run above ("The parasite radio"), and on another day a radio receiver, a
  HackRF, played a strong music station there. The oscilloscope's 20 MHz limit weakens the FM radio
  in the captures without taking it out. `--low-pass` takes almost all of it out of the traces that
  spa.py and cpa.py use ("The filter"). "Less noise: a ground spring or a coax cable" looks for
  where it gets in on our second board.
- Two spikes. In the top panel the average dips deepest at the two edges of the trigger pulse, at
  0 µs and 2.25 µs. They come with the trigger pin's switching, not with the check, and show before
  the shunt too ("Along the supply"). With the tip on GND the average moves by less than 4 mV at
  those two edges, about as little as elsewhere.
- The direction. More current pulls T.VCC down, so the probe shows the chip's work as dips. Our
  pickup's transformer is connected the right way round ("What the pickup needs"), so through it
  the same work shows as peaks.

### Along the supply

![The three points along the supply, drawn](docs/img/setup_along_supply.png)

![The check of "0" at three points of the supply](docs/img/plain_3_along_the_supply.png)

Here, the same evening, the probe moved along the supply of our first board while the chip ran
the same check, 64 captures at each point. From 2.6 µs to 8 µs, after spa.py's filter, the average
spans 5 mV at T.+3.3V, where the supply comes in, about as little as the 3 mV with the tip on GND;
7 mV at R1's supply end, after R5 and C6; and 75 mV at T.VCC, after the shunt. The 7 mV is radio
left in the average, plus short, fast wiggles from 5.6 µs to 7.2 µs, when we think the chip starts
to send its answer ("Noise, and why we average"). Below 40 MHz, the average at R1's supply end spans
1 mV, as with the tip on GND. Away from the trigger's edges, the capacitors hold that end nearly
still, and the chip's current shows after the shunt. At T.+3.3V the supply already came in about as
quiet as with the tip on GND, so these captures cannot show the R5 and C6 filter at work. The spikes
at the trigger's edges show before the shunt too: about 20 mV at T.+3.3V and about 23 mV at R1's
supply end, while with the tip on GND the average moves by less than 4 mV there.

### A second board, with only C1 on its supply

![The second Notduino](docs/img/plain_nobulk.jpg)

Our second Notduino has R1 of 51 Ω like the first, R5 and the 8 MHz crystal, but C2 to C7 are left
out, so of the supply's capacitors only C1, 100 nF, remains, after R5. For the parts we plug in and
take out, the LED of the next section in C3's holes and later a capacitor in C6's, we use Mill-Max
0132-0-15-15-30-27-04-0 pin receptacles: their tail, 0.020 in (0.51 mm) across, fits the board's
small holes and is soldered there, and they take leads from 0.015 in to 0.025 in (0.38 mm to
0.64 mm) across [30]. The board's chip was new, and we set it up as "A new chip" says. In these runs
no jumper sat on JP2, as "Build the board" asks, except in the coax runs of "Less noise: a ground
spring or a coax cable". The serial adapter and the probes go where they went on the first board.

One night, with the LED of the next section off, spa.py through the probe with its long ground clip
found the password, but without `--low-pass` it took 4,579 captures and 653 s, with M up to 16, and
with `--low-pass` 581 captures in 85 s. cpa.py found the key from 1,500 traces in 258 s without the
option, and from 400 in 67 s with it. These were that night's first runs with the LED off, one of
each; the table at the end of "Less noise: a ground spring or a coax cable" has the others. The
chip's signal at T.VCC spanned 82 mV over the check, against 75 mV on the first board ("What the
probe sees"), but a typical capture carried 11.3 mV rms of noise after spa.py's filter and before
the alignment, against 3.9 mV there. Split by frequency, on the captures as they came, a typical
capture carried 1.5 mV from 0.5 MHz to 20 MHz, as on the first board, and 11.0 mV in the FM band,
against 2.83 mV: radio, which `--low-pass` takes out ("The filter"). How much radio the wires pick
up depends on how they lie and what is near them, and it changes from hour to hour. That night, with
the LED off and no capacitor at C6, the FM band read 6.8 mV to 11.3 mV with the long clip as it
first lay, and 2.0 mV once the clip sat closer to the probe's hook ("Less noise: a ground spring or
a coax cable"). On another night, on the same board, also with the LED off and no capacitor at C6,
the 10X probe with its long clip read 1.6 mV to 3.9 mV in that band. So these runs cannot tell what
the board itself changes. Build the kit as NewAE ships it, as "You need" says: this second board is
an experiment. The next section blinks an LED on its supply, then puts one bulk capacitor back,
220 µF at C6.

### Noise on purpose: the LED

To show what noise does, we add some on purpose: a red LED that blinks 100,000 times a second on the
board's supply. At that speed it looks lit all the time.

You do not need to make noise like ours: we add it only so that you can compare captures with
different noise and see what each change does. On the second board the LED's long leg (the
anode) sits in a receptacle in C3's hole nearer R1, on the supply between R5 and R1. A white wire
joins the LED's short leg to IO7 of the Bus Pirate 6, whose GND wire goes to one of JP2's GND pins.
JP2's six pins sit as the schematic draws them: the row next to R1 holds R1's two ends, the middle
row goes to the SMA connectors, and the row next to the JP2 label, pins 5 and 6, is GND. When IO7 is
low the LED is on; when IO7 is high it is off. The Bus Pirate 6 has a 120 Ω series resistor on each
IO pin [29], which limits the LED's current; with another tool, put about 120 Ω in series with the
LED. Wire the LED and the Bus Pirate's GND with the serial adapter unplugged, as for any wire ("Good
habits"), then plug the adapter back in. The commands below set the LED blinking at 100 kHz.

On a kit built as NewAE ships it, C3's holes hold their capacitor. JP2's pin 1, R1's supply end, is
the same point: the LED's long leg goes there. We tried it on our first board, the day of "What the
probe sees". Blinking, the LED lowered T.VCC by 0.18 V on average, from 3.07 V to 2.89 V, under the
3.0 V that "The probes" asks for, and barely changed the captures, since C6 holds the supply nearly
still ("The board"). The lessons' commands found the password with 811 and 963 captures and the key
with 300 traces, against 425 to 963 captures and 300 traces without the LED that day.

![JP2's three rows of pins](docs/img/plain_jp2.jpg)

JP2 on our first board, with no jumper on it; the second board's is the same.

![The LED and the Bus Pirate 6 on the second board, drawn](docs/img/setup_led.png)

On the second board we kept R5 at 51 Ω for this experiment, because the mountains below come from
it. The LED's current goes through R5 too and pulls T.VCC down: in DC it read 3.08 V on average with
the LED off, and 0.18 V less, 2.90 V, with it blinking. Smoothed over 250 ns, T.VCC sat under 2.9 V
for about 5 µs of every 10 µs, down to about 2.8 V. That is below the 3.0 V that "The probes" asks
for. The reset at low voltage of "The shunt's size" acts on drops that last more than 2 µs, a figure
that the data sheet gives only as a guideline [8], so a chip whose level sits near 2.9 V may reset.
Ours kept running. On our fourth board, with a 10 Ω shunt at R1 and the LED blinking, T.VCC read
2.94 V to 2.95 V on average, and both attacks still worked through the pickup. If yours resets with
the LED blinking, unplug the serial adapter and the Bus Pirate 6, then put a wire in R5's place as
"The probes" says. We have not tried the LED that way.

#### Set the LED blinking

Plug the Bus Pirate 6 into the PC, and open it in a serial terminal: it shows up as two serial
ports, and its terminal is the one that answers when you press Enter. With miniterm, leave out
`--dtr 0` and add `--eol CR --raw`: our runs opened its port with DTR on and ended each command with
a CR alone. `--raw` passes what the Bus Pirate sends to miniterm's window unchanged. Without it, the
line you type comes back on a new line at every key, with codes such as `[0K` shown as text. On
Windows 11, run it in Windows Terminal (type Terminal in the Start menu): in our tests, the older
console window, conhost, showed those codes even with `--raw`. If the Bus Pirate first asks about
VT100 color mode, answer `n`. Then type the text after each `>` and press Enter: `m dio`, `W 3.3`,
`G 7`, then `100kHz` and `50%` when it asks. The other lines are its answers. We used the Bus Pirate
firmware from its main branch at commit 7c564eb:

```console
HiZ> m dio


Mode: DIO

DIO> W 3.3

3.30V requested, closest value: 3.30V
300.0mA requested, closest value: 300.0mA
Undervoltage limit: 2.96V (10%)

Power supply:  Enabled
Vreg output: 3.3V, Vref/Vout pin: 3.2V, Current: 6.5mA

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

`W 3.3` turns on the Bus Pirate's power supply at 3.3 V on its VOUT pin. Its IO pins need a voltage
there to work [29]. Leave VOUT unconnected. `G 7` makes IO7 switch at 100 kHz, high half of the time
and low the other half. `g` stops it and leaves the LED off. Stop it before you load firmware: on
our fourth board avrdude failed with the LED blinking ("USB, supplies and the other devices").

#### What the LED does

![The LED in a receptacle at C3](docs/img/plain_nobulk_led.jpg)

![The second board with the LED and the Bus Pirate 6](docs/img/plain_nobulk_bench.jpg)

The red LED lit in this photo is the board's power LED. The one we added is dark here.

With the LED blinking, the oscilloscope shows mountains: T.VCC climbs and falls every 10 µs, with
the chip's fast wiggles on top. Here they are at 5 µs a division, the time base cpa.py leaves on the
oscilloscope, where seven of them fit on the screen (spa.py's 2 µs a division shows fewer and wider
ones):

![The LED blinking: mountains](docs/img/plain_screen_led_on.jpg)

With the LED off, the same screen shows no mountains: the chip's wiggles on a flat line, and two
bursts of noise, 43 µs apart, whose source we do not know:

![The LED off: no mountains](docs/img/plain_screen_led_off.jpg)

The LED takes its current from the supply between R5 and R1, the same point that feeds R1 and the
chip. On this board only C1's 100 nF sits there. When IO7 goes low and the LED lights, its current
comes out of C1, faster than R5 can bring it back, so the voltage there slides down; when IO7 goes
high and the LED goes dark, R5 fills C1 up again, and the voltage slides back up. T.VCC sits on the
other side of R1 from that point, so it slides too, 100,000 times a second. Each slide lasts 5 µs,
until the LED switches again. The climb curves as a capacitor filling through a resistor does, on a
time scale of about 51 Ω × 100 nF = 5.1 µs. The fall starts steeper and flattens sooner, because the
lit LED drains C1 too. With the LED off, nothing on the supply switches like that: the point moves
only with the chip's own current, and the probe sees the chip's work and the noise.

![The LED's mountains at T.VCC, and a bulk capacitor](docs/img/plain_4_led_mountains.png)

Smoothed, each point replaced by the average of the 250 ns around it, which leaves the chip's
wiggles out (250 ns is two ticks of its clock), each capture spans about 40 mV with the LED off and
about 200 mV with it blinking. Then, with the serial adapter unplugged, we put a 220 µF electrolytic
into the receptacles at C6, its negative leg in the hole marked with a minus sign. With the LED
blinking, captures taken the same way span about 34 mV, and the mountains are gone. The LED's
current now comes out of the big capacitor, whose voltage hardly moves.

With the LED blinking and no bulk capacitor, spa.py needed 4,595 captures and 655 s without
`--low-pass`, with M up to 16, about as many as with the LED off that night ("A second board, with
only C1 on its supply"). With `--low-pass` it needed 766 captures in 112 s, against 581 with the LED
off. cpa.py took 1,900 traces without the option and 600 with it, against 1,500 and 400 with the LED
off, one run each. spa.py's filter, which weakens what is slower than 0.5 MHz and takes away almost
all of what is slower than 0.3 MHz, takes most of the 100 kHz mountains out. After the filter, in
the 64 captures we took before each of these spa.py runs, a typical capture, not lined up, strayed
from the average by 10.4 mV and 11.8 mV rms with the LED blinking, against 11.3 mV and 11.6 mV with
it off, most of it radio. From 0.5 MHz to 20 MHz it carried 2.2 mV and 2.3 mV with the LED blinking,
against 1.5 mV with it off: the filter leaves some of the LED's noise there.

With 220 µF at C6, one run each:

| Second board, 220 µF at C6 | LED off | LED at 100 kHz |
|---|---|---|
| SPA without `--low-pass` | stopped by us at 20 minutes, at M = 64, with two characters found | the same |
| SPA with `--low-pass` | 579 captures in 85 s | 883 captures in 129 s |
| CPA without `--low-pass` | 2,600 traces in 484 s | 3,400 traces in 661 s |
| CPA with `--low-pass` | 300 traces in 50 s | 600 traces in 102 s |

The capacitor took the mountains away, but it did not make the attacks faster. With `--low-pass`,
the runs with the capacitor came out much like those without it: 579 and 883 captures against 581
and 766, 300 and 600 traces against 400 and 600. Without `--low-pass` they were slower, and the
radio was no weaker: in the 64 captures before the spa.py runs, the FM band read 9.9 mV to 11.4 mV
without the capacitor, and 11.7 mV and 17.2 mV with it. Once we took it out again, with the board on
and nothing else moved, the band read 6.8 mV, and spa.py took 2,427 and 2,271 captures without
`--low-pass` and 581 and 540 with it. These runs cannot tell what the capacitor changed from what
the radio did. On another morning we plugged the capacitor in and took it out again, the board on
and no wire moved: the FM band read 17.7, 17.1 and 16.4 mV, out, in and out, so the capacitor did
not bring the radio in. With the LED blinking, out, in and out, the smoothed captures spanned 201,
29 and 201 mV.

![Pin receptacles at C6, with the capacitor in them](docs/img/plain_receptacles.jpg)

The 220 µF capacitor in the receptacles at C6; C8, C9 and the crystal sit in receptacles too.
The 200 on C9 is the code for 20 pF, inside the data sheet's 12 pF to 22 pF [8].

### Less noise: a ground spring or a coax cable

On our second board, the same night as the runs above, most of the noise through the probe with its
long ground clip was in the FM band, from 80 MHz to 110 MHz, whose strongest peak sat near 87.8 MHz,
the station of "What the probe sees". With the LED off and no capacitor at C6, a typical capture of
"0" carried 6.8 mV to 11.3 mV rms there, against 1.5 mV from 0.5 MHz to 20 MHz, split as "What the
probe sees" does.

We think the radio gets in through the loop made by the tip on T.VCC, the long ground clip and the
board between T.VCC and the clip's GND: a radio wave through a loop of wire makes a voltage around
it, as in an antenna. The runs of that night fit that. The FM band read 6.8 mV with the long clip,
1.0 mV with the ground spring in its place, and 2.0 mV with the long clip back, lying closer to the
probe's hook than before, which made the loop smaller. The radio also drifts: earlier that night,
with the probe and its clip not moved and the LED off, the band read 11.0 mV to 11.7 mV in the first
hour, and 6.8 mV an hour and a half later, while C6 went in and out ("What the LED does").

On the morning of the capacitor test at the end of "What the LED does", we also changed one thing at
a time on this board, most of the time with the oscilloscope running on its own, with no trigger.
With the tip on T.VCC and the long clip on the board's GND, the FM band read 8.1 mV, and 4.3 mV with
the serial adapter unplugged, which also turned the board off: the radio gets in even with no power.
With the tip on GND next to its clip, it fell to 0.84 mV, about the 0.86 mV it read with the probe
off the board and its clip on its own tip, most of it the oscilloscope's own noise. In both places
the long lead still makes a loop with the probe, so here that loop alone picked up little. On our
first board, the tip on GND next to its clip picked up as much of the FM band as on T.VCC, 2.83 mV
("What the probe sees"), so there the radio may get in through that loop alone.

![The long ground clip's loop and the ground spring's, drawn](docs/img/setup_spring.png)

A ground spring makes that loop tiny. Unplug the serial adapter, take the probe off the board, then
take off its hook and its long ground lead with the clip: the spring goes onto the probe's ground,
the metal ring behind the tip, and its free end touches a GND point a few millimeters away. Ours
touched one of JP2's GND pins while the tip sat on T.VCC's solder joint, both from the back of the
board. To reach the back, turn the board over onto something that does not conduct, and check that
the trigger probe's hook and clip are still in place before you plug the adapter in:

![The tip on T.VCC, the spring on GND, from the back of the board](docs/img/plain_spring.jpg)

The spring is the oscilloscope's ground, as the clip was, so its free end goes on GND only: on JP2's
pin 5 or 6, with no jumper on JP2, as "Build the board" asks. Pins 1 and 2, the row next to R1, are
R1's two ends, and the spring on either would join it to GND, a short circuit ("The oscilloscope's
ground"). With the board off, check with the multimeter on its ohms range that the pin you will
touch reads under 1 Ω to the GND test point next to the RST button, and still does after a few
seconds. The spring has no hook, so something must hold the probe still. The photo shows ours held
by hand, that other morning: two of our three tries that way lost the contact. The long ground lead
was still on the probe there; take yours off, as above. For the runs in the table below, a stand and
a clip held the probe, with no hand on it, and it stayed put through four spa.py runs and two cpa.py
runs, about 6 minutes. Put the probe in place with the serial adapter unplugged, then plug the
adapter in and run spa.py as in "Run the SPA yourself". If it slips, lift it off, press Ctrl+C and
unplug the serial adapter before you put it back.

With the spring, a typical capture carried 1.0 mV in the FM band, and 1.5 mV from 0.5 MHz to
20 MHz as with the long clip. spa.py found the password at M = 1 every time: 271 captures in 40 s
or 41 s, twice without `--low-pass` and twice with it. 271 captures is the fewest spa.py takes
("Run the SPA yourself"), so these runs cannot show what the option adds here. cpa.py found the key
from 300 traces in 50 s, with and without `--low-pass`, one run each.

NewAE's guide connects the oscilloscope through the SMA connector [1], and a coax cable leaves
almost no loop at the board. Its shield joins the board's GND right at the connector. With the
serial adapter unplugged, take the 10X probe off the board and channel 1, and put a jumper on JP2's
pins 2 and 4, one above the other in the column nearer the T.VCC test point (the row next to R1 and
the middle row): it joins T.VCC to the SMA connectors. Never put it across the row next to R1: that
shorts R1. Then run a coax cable from either SMA connector to channel 1. Put no 50 Ω terminator on
channel 1 here: the SMA connector carries T.VCC's 3 V, and 50 Ω would draw about 20 mA through R5
and R1 and pull T.VCC down to about 1 V, where the chip resets. The cable does not divide the
signal, so channel 1 is set to 1X: `--coax` sets AC coupling, 1X and 0.02 V a division. If spa.py or
cpa.py asks for `a larger volts per division`, add `--volts-per-div 0.05`, one step above that 0.02.
The cable also keeps the chip's fast changes, unlike the probe at 1X below: that night, with the
LED off and no capacitor at C6, 80 mV came through it, against 77 mV to 90 mV through the 10X
probe. If the jumper is off, only what leaks across JP2 reaches the cable on this board, about
1.4 % of the signal in our captures, and spa.py slows down: our run warned that the traces spanned
only 3 codes, climbed to M = 16 and had found six characters when we stopped it, after 10 minutes.

![The jumper on JP2 and the coax cable from X1, drawn](docs/img/setup_coax.png)

![The coax cable from the SMA connector to channel 1](docs/img/plain_coax.jpg)

Then plug the serial adapter back in. With the password firmware for spa.py and the AES firmware for
cpa.py (loaded as "Load the firmware" and "Run the CPA yourself" say):

```
venv\Scripts\python spa.py --port COM5 --coax
venv\Scripts\python cpa.py --port COM5 --coax --traces 10000 --every 100
```

Through the cable at those settings, a typical capture carried 1.0 mV in the FM band and 1.2 mV
from 0.5 MHz to 20 MHz. spa.py found the password at M = 1, 271 captures in 40 s or 41 s, twice
without `--low-pass` and twice with it, and cpa.py found the key from 200 traces in 34 s without it
and from 400 in 68 s with it, one run each. With the long ground clip as it first lay that night,
cpa.py had taken 1,500 traces without `--low-pass` and 400 with it ("A second board, with only C1
on its supply").

![The noise of one capture, frequency by frequency](docs/img/plain_5_noise_by_frequency.png)

Each line is the noise left in a capture once the average of its 64 is taken out, frequency by
frequency: at each frequency, the median of the 64 captures. With the long ground clip, peaks stand
up from 87 MHz to 106 MHz, the strongest at 87.8 MHz with 4.3 mV; with the spring it falls to
0.26 mV, and through the cable to 0.74 mV, about three times the spring's. On that other morning the
cable's 87.8 MHz peak read 0.29 mV, near the spring's 0.22 mV, and 1.17 mV later, with another USB
hub and the cable put back. So we think that not all of the cable's radio comes in through the loop
at the board, but the radio also drifts on its own, and these captures cannot tell the two apart.
Above about 10 MHz the cable's line sits at about half the spring's or lower, outside its spikes,
because the 10X probe divides the signal by 10 before the oscilloscope adds its own noise, and the
cable does not ("What the probe sees"). Above 110 MHz it sits at about a fifth of the spring's: that
noise also grows with the volts per division, and the oscilloscope's input ran at 0.02 V a division
with the cable, twice the 0.01 V it ran at behind the 10X probe. All three lines show spikes at
multiples of 8 MHz, the chip's clock, strongest at 16 MHz; on the cable's line, which sits lower,
they can be seen past 120 MHz. These 64 captures are not lined up: their timing spreads by 0.5 ns to
0.7 ns (standard deviation), so the average does not take the clock's edges out. The spikes at
62.5 MHz, 125 MHz and 250 MHz are the oscilloscope's own: an eighth, a quarter and a half of its
500 MSa/s.

Keep the probe at 10X: at 1X our probe, a Siglent PP215, passes only DC to 6 MHz [20], less than the
chip's 8 MHz clock. Keep the 20 MHz limit on, as spa.py and cpa.py set it: on that other morning, at
10X, after spa.py's filter but before the alignment, a typical capture's noise was 29.8 mV rms with
the limit off, against 6.2 mV with it on, and almost all of the difference was FM radio.

The table sums up that night on the second board, the LED off and no capacitor at C6. Both bands
are rms, split as in "What the probe sees". Each spa.py and cpa.py number is one run's captures or
traces; 271 captures is the fewest spa.py takes.

| Second board, the LED off | 0.5 MHz to 20 MHz | FM band | spa.py without `--low-pass` | spa.py with it | cpa.py without | cpa.py with |
|---|---|---|---|---|---|---|
| 10X probe, long ground clip | 1.5 mV | 6.8 mV to 11.3 mV | 4,579, 2,427 and 2,271 | 581, 581 and 540 | 1,500 | 400 |
| 10X probe, the long clip closer to its hook | 1.5 mV | 2.0 mV | 271 and 384 | 271 and 423 | 300 | 300 |
| 10X probe, ground spring | 1.5 mV | 1.0 mV | 271 and 271 | 271 and 271 | 300 | 300 |
| Coax cable, `--coax`, the jumper on JP2 | 1.2 mV | 1.0 mV | 271 and 271 | 271 and 271 | 200 | 400 |

With the long ground clip as it first lay, spa.py took 2,271 to 4,579 captures without `--low-pass`
("The filter") and 540 to 581 with it, in three runs each way, and cpa.py took 1,500 traces without
it and 400 with it, in one run each way. With the spring or the cable, every spa.py run took 271
captures, with the option and without it, so those runs cannot show what it adds there. Through the
cable on our fourth board, with a 10 Ω shunt and no LED blinking, spa.py took fewer captures with
the option than without it on one of two days ("A bigger shunt: more signal, and more noise", "The
setups side by side"). Keep the long clip's loop small, or use the spring or the cable where the
board allows them; with the long clip, keep `--low-pass` on.

## The parasite radio

This part is optional: you need it neither for the lessons nor to build and run the pickup.

The probe's long ground lead picks up more than noise: a strong peak in the FM band, at 87.8 MHz, is
a music station ("What the probe sees", "Less noise: a ground spring or a coax cable").
parasite_radio.py plays that station on the PC, out of the oscilloscope's own samples: a parasite
radio, living off a wire that nobody meant as an antenna. It needs the 10X probe on channel 1, its
long ground clip on GND with the lead hanging and its tip on T.VCC, as in "The probes". It talks
only to the oscilloscope, so the board may run any firmware; with the board off, the probe picked up
about half as much FM radio ("Less noise: a ground spring or a coax cable").

An FM station sends a wave at its frequency, here 87.8 million times a second, and the music
moves that frequency up and down by up to 75 kHz [31]. The program sets the oscilloscope to take
14 million samples, 5 million a second, for 2.8 s, with the 20 MHz limit off, since it would weaken
the station. That rate is far too slow for 87.8 MHz, on purpose: a wave faster than half the
sample rate shows up in the samples as a slower one, folded down to its distance from the nearest
multiple of the sample rate. This is called aliasing. 90 MHz is the multiple of 5 MHz nearest to
87.8 MHz, so the station lands at 2.2 MHz. The chip's own clock lines fold down too: 8 MHz lands at
2 MHz, and 16 MHz at 1 MHz. The program keeps a band 240 kHz wide around 2.2 MHz and follows how the
frequency there moves: that movement is the sound. Then it filters the sound to 15 kHz and undoes
the station's boost of the high notes, as an FM radio does, and plays it.

![The parasite radio: the station folded down, and demodulated](docs/img/radio_1_spectrum.png)

A stereo station also sends a 19 kHz tone, the pilot, and its stereo part, left minus right, around
38 kHz [31]. The figure shows one record from our third board. In its lower plot the pilot stands
60 dB (1,000 times) above the middle level around it, from 17 kHz to 21 kHz. The program prints the
same measure for each piece, as in `the stereo pilot 55 dB above the rest`. On another day, two live
runs at these settings on our first board gave 51 dB to 56 dB in their 16 pieces of 2.8 s: the
program read the station right. In the upper plot, the thin spike on top of the station is one of
the chip's own lines, at 12.8 MHz, which also lands at 2.2 MHz. While our firmware waits for a byte
from the serial adapter, the chip goes around a loop of 5 ticks, 1.6 million times a second, so its
current also has lines at multiples of 1.6 MHz: 12.8 MHz is the eighth. Most of the other thin lines
are the chip's too, or the oscilloscope's own, in step with its sampling. The humps are the rest of
what the probe picks up, folded down too. The FM stations are the radio that the 20 MHz limit
weakens in spa.py's and cpa.py's captures; `--low-pass` takes almost all of it out of the traces
they use ("The filter").

From the `rfsnitch` folder:

```
venv\Scripts\python parasite_radio.py --scope 192.168.1.50 --station 87.8
venv\Scripts\python parasite_radio.py --scope 192.168.1.50 --station 87.8 --wav radio.wav
```

Put the frequency of a strong local FM station in place of 87.8, and the oscilloscope's LAN address,
from its LAN settings ("Let Python reach the oscilloscope"), in place of 192.168.1.50. Without
`--scope` it tries the address in `RFSNITCH_SCOPE_LAN`, then USB, as spa.py does. Ctrl+C stops it,
and `--wav` keeps all the sound in a file. Without `--station` it looks at every place where
broadcast channels fold and takes the one whose pilot stands out most; stations that fold onto the
same place cannot be told apart, so it names them all, and the one it takes may not be the one you
want. The program undoes Europe's boost of the high notes, 50 µs; where stations use 75 µs, as in
the United States [31], add `--deemphasis 75`.

The default, `--time-per-div 0.2`, gives pieces of 2.8 s; `0.1` gives 1.4 s and `0.5` gives 7 s.
We liked 0.2 best. A station within 0.1 MHz of a multiple of half the sample rate folds too close
to 0 Hz or to half the sample rate for the program to play it. At 0.2 (5 MSa/s) that means a
multiple of 2.5 MHz, such as 92.5 or 100 MHz; at 0.1 (10 MSa/s) a multiple of 5 MHz, and at 0.5
(2 MSa/s) a multiple of 1 MHz: pick another station or time base. A capture took 2.4 s to come in
over the LAN. Over USB it took 19 s one night and 3.4 s on another day, so use the LAN: you hear
2.8 s of sound, then a few seconds of silence while the next piece comes in. The sound plays through
winsound on Windows, aplay on Linux and afplay on macOS; we have tried only Windows.

## The pickup: a transformer and a capacitor

Our pickup reads the shunt in another way: a small transformer across it, with a 100 nF capacitor in
series, passes the changes in its voltage to the oscilloscope, straight or through an amplifier. The
probe of the lessons reads one end of the shunt against GND; the pickup reads the voltage across the
shunt and puts no ground clip on it ("Across the shunt with two probes and Math").

To build one, go to "What the pickup needs", "Build the pickup", "Wire it" and "The SPA through the
pickup", in this order. The sections before them say how it works: you can read them later.

### The coil

A coil is a wire wound in turns. A current through it makes a magnetic field, the kind a magnet has.
A steady current makes a steady field, and then the coil acts as a plain wire: a coil of one of our
transformers reads 0.2 Ω on a multimeter. When the current changes, the field changes, and a
changing field makes a voltage in the coil that pushes against the change: the faster the change,
the harder the push. So a coil lets a steady current through and holds back fast changes, the other
way round from a capacitor. A heavy wheel in a water pipe does the same:

![A coil as a heavy wheel in a water pipe](docs/img/concept_coil.png)

### The transformer

A transformer is two coils of wire around one core, a piece of magnetic material. A changing current
in the first coil, the primary, makes a changing magnetic field in the core, and that changing field
makes a voltage in the second coil, the secondary. A steady current makes a steady field, which
makes no voltage, so a transformer, like a capacitor, passes only changes. Ours, the Mini-Circuits
T1-1T-X65+, is 1:1: the secondary gives about the voltage the primary gets [32], so it does not make
the signal bigger. It is made for changes from 0.08 MHz to 200 MHz [32], and the chip's bursts,
which repeat 8 million times a second, fall inside that range. At 8 MHz the transformer does not
hold back the changes as a lone coil would: "Impedance: the pickup on the shunt" below says why. No
wire inside the transformer joins its two coils: the voltage gets across through the core. If you
swap the two ends of either coil, the voltage on the secondary turns upside down. We call the
transformer with its 100 nF capacitor the pickup.

![A transformer with a steady and with a changing current](docs/img/concept_transformer.png)

A capacitor alone, from one end of the shunt to the amplifier, also passes the changes, and with
nothing else on the supply it did about as well in our tests. But a supply is never perfectly
steady. When it moves slowly, both ends of the shunt move together, and a capacitor alone passes
that movement on, because the amplifier then sees one end of the shunt against GND. The primary sits
across the shunt, so the transformer gets only the difference between the two ends, and a slow
movement of the whole supply hardly reaches it. A fast one does: the chip's side of the shunt holds
a little charge, like a small capacitor, and to follow a fast movement it needs a current through
the shunt. In our tests on our third board, whose 100 nF capacitor under JP2 joins T.VCC to the SMA
connectors, the noise of an LED on the same supply, blinking 100,000 times a second, came through
the transformer about 56 times weaker than through that capacitor alone. With the LED at 3 MHz, the
noise came through the transformer a third to a half as strong as through the capacitor. With the
LED faster than about 9 MHz, it came through the transformer stronger than through the capacitor. A
smaller capacitor holds back more of the slow changes, whether they come from the supply or from the
chip: with 1 nF in place of the 100 nF, a 100 kHz wave fed into the supply came through about 17
times weaker, and the chip's signal at 8 MHz about as strong.

### The amplifier and the 50 Ω load

The voltage across the shunt is small, so an amplifier can make it bigger before the oscilloscope
records it. You can leave it out ("What the pickup needs"). Ours is an LNA, a low noise amplifier,
made to add little noise of its own. Noise is the random wiggle that every circuit adds. The
amplifier's gain is how many times bigger it makes the signal. The module is marked "Gain: 32dB" and
"Vcc: 5V": decibels (dB) measure a ratio, and 32 dB is about 40 times in voltage. On the Notduino
with our earlier pickup ("Build the pickup"), we measured the part of the chip's signal at the
clock's frequency, 8 MHz, a smooth wave that rises and falls once each tick: 12 mV peak to peak
(from its lowest to its highest point) at the chip's VCC pin, and 382 mV at the amplifier's output.
That is 32 times bigger, through the transformer and the amplifier together, a little less than the
40 times of the marking, and the transformer's loss explains a small part of the difference [32].
The amplifier alone gave about the same gain: on our fourth board, a sine wave fed into the supply
came out about 31 to 32 times bigger with it than without it, for the same tone at T.VCC, from 5 MHz
to 10 MHz ("A tone on the supply, from 0.1 MHz to 30 MHz"). The gain of a radio amplifier is given
for 50 Ω on both sides. Here the signal comes off a 10 Ω shunt, and the amplifier's input seems to
be above 50 Ω, so our gain and the marking need not agree.

A coax cable made for 50 Ω, a wire inside a round shield, takes the amplifier's output to the
oscilloscope. Amplifiers made for radio, like this one, are made to feed a 50 Ω load, the resistance
at the far end of the cable, and the cable passes the signal cleanly into 50 Ω. Into any other load,
part of the signal bounces back up the cable, nearly all of it at 1 MΩ, and the oscilloscope's input
is 1 MΩ. So a terminator, a 50 Ω resistor in a small plug on channel 1, gives the amplifier the load
it is made for. Keep it there with no amplifier too, as in our runs: the transformer is made to work
with 50 Ω on each side ("Impedance: the pickup on the shunt").

The amplifier's output also has a limit, which its seller does not give: into 50 Ω the chip's signal
stopped at about +0.9 V. On our fourth board, at 0.5 V a division, where channel 1 goes up to
+2.48 V, ten captures of the attempt "0" through it went from -0.54 V to +0.90 V. A 10 dB attenuator
is a small SMA part that makes a signal about 3.2 times smaller into a 50 Ω load. With one between
the transformer and the amplifier, ten captures of the same attempt went from -0.20 V to +0.56 V:
the low side came out 2.7 times smaller, the high side only 1.6 times. In our chain the attenuator
divides by less: on our third board it made the whole trace about 2.5 times smaller, about what the
low side shows here. So without the attenuator the amplifier flattened the tops of the highest
peaks. Both attacks still found the password and the key through it ("The SPA through the pickup",
"The CPA through the pickup"). Into 50 Ω the attenuator divides by about 3.2 whatever drives it, and
here it divided by 2.5 to 2.7, so by our reckoning the amplifier's input is above 50 Ω.

### Where the secondary gets its ground

The secondary's two ends go to the transformer's SMA connector, a small round connector that screws
on: one end to its center pin, the other to its shell, the metal around it. Nothing else touches the
secondary, so it has no ground of its own, like a battery on a table. The amplifier screws onto that
SMA, so the shell joins one end of the secondary to the amplifier's ground, and the coax's shield
joins that ground to the oscilloscope's. With no amplifier, the coax's shield joins the shell
straight to the oscilloscope's ground. Either way, the secondary's end on the shell becomes the
oscilloscope's 0 V. The changing field pushes along the coil, and that push is the voltage between
its two ends: with one end held at 0 V, it moves the other end, the one on the center pin, above and
below 0 V:

![Where the secondary gets its ground](docs/img/concept_ground.png)

On our bench the oscilloscope's ground also meets the board's GND through other cables. The trigger
probe's ground clip sits on GND ("Wire it"). A USB cable has a ground wire, and the oscilloscope and
the serial adapter both go to the PC by USB.

### Impedance: the pickup on the shunt

Impedance is how much a part holds back a current that changes, in ohms. For a resistor it is its
resistance, at any speed of change. A capacitor holds back slow changes more than fast ones, and a
coil fast ones more than slow ones. The transformer is sold as a 50 Ω part, made to work with 50 Ω
on each side, but there is no 50 Ω inside it. At the chip's 8 MHz, well inside its range, the
secondary gets about the primary's voltage and both coils carry about the same current, so by V = I
× R the primary behaves like the load on the secondary. With no amplifier, that load is the 50 Ω
terminator. With ours, it is the amplifier's input, 50 Ω, says its seller. We have not measured it,
and our attenuator points to more ("The amplifier and the 50 Ω load"). If it is 50 Ω, the pickup
puts about 50 Ω across the 10 Ω shunt. Each change of the current from the supply splits between the
two, and a sixth of it goes through the pickup. So each milliampere of the whole change makes 8.3 mV
across the shunt, against 10 mV without the pickup, and the amplifier gets about 8.3 mV. With more
than 50 Ω there, less of the current goes through the pickup. At 8 MHz the chip also takes part of
each change of its current from its own charge, and that part crosses neither ("A bigger shunt: more
signal, and more noise"). The drawing takes the seller's 50 Ω and leaves that part out:

![Impedance, and the pickup across the shunt](docs/img/concept_impedance.png)

The 100 nF in series with the primary keeps steady current out of it. To a steady current the
primary is only a coil of wire, a fraction of an ohm, so without the capacitor most of the chip's
steady current would take that easy path around the 10 Ω shunt, through the coil. At the chip's 8
MHz the capacitor holds back almost nothing:

![What the pickup's capacitor does](docs/img/concept_bypass.png)

### What the transformer keeps away from the amplifier

At power-on a capacitor alone and the transformer differ too. Our third board has no large capacitor
on its supply to slow it down, so when it powers up, its supply rises from 0 V to about 3 V in 20 µs
to 100 µs. A 100 nF capacitor alone passes the fast part of that rise to the amplifier as a pulse,
and the transformer only the small difference across the shunt:

![What the transformer keeps away from the amplifier at power-on](docs/img/concept_protect.png)

Into a 50 Ω load, in place of the amplifier, the most that came out was 820 mV through the capacitor
alone and 72 mV through the transformer. With 1 nF in place of the 100 nF ("The transformer"), the
capacitor alone would pass less of that rise; we have not tried it. The amplifier's seller gives no
limit for its input, so we do not know whether 820 mV would harm it.

### A differential probe, and the pickup

A differential probe does the subtraction of "Across the shunt with two probes and Math" inside the
probe itself. It has two tips, neither of them a ground clip, and an amplifier that sends their
difference to one channel [12], as long as both tips stay within the voltages its manual allows
[33]. It ignores what is common to both ends of the shunt far better than two probes and Math, over
a wider range of frequencies [12], [33]. "A differential probe: NewAE's CW501" compares one with a
10X probe and with the pickup.

Our pickup puts no ground on the shunt either, so it makes no short. The transformer's primary sits
across the shunt and touches no ground, no wire joins it to the secondary, and one end of the
secondary becomes the oscilloscope's ground ("Where the secondary gets its ground"). The
transformer's data sheet promises nothing about how much voltage it can hold between its two coils
[32], so keep it on low-voltage boards like ours, at 3.3 V or 5 V. "The transformer" says how much
of a moving supply still gets through it.

![Across the shunt with no ground clip on it](docs/img/ground_differential.png)

### What the pickup needs

You keep the bench of "With only an oscilloscope", all but the 10X probe on channel 1. If you have
one board, do the two lessons first: the 10X probe needs fewer captures on the kit's 51 Ω shunt than
on 10 Ω ("What to buy first"). Then, for the pickup, buy:

| Part | What to look for |
|---|---|
| The transformer, a Mini-Circuits T1-1T-X65+ [32] | If it is sold out, its maker also sells the T1-1T+, with the same ratings and the same pin numbers (https://www.minicircuits.com/pdfs/T1-1T+.pdf). Its leads stick straight out of its sides, so you would have to bend them down to plug it into the socket below. We have not tried that one |
| A 100 nF capacitor, C0G, also called NP0 | A ceramic whose value barely changes with temperature and time. Ours is a 1206, a small block with no wire legs |
| A 10 Ω resistor | With wire legs, like the kit's. It goes at R1, in place of the kit's 51 Ω ("The shunt's size" says why) |
| An eight-pin socket for a chip | Shops call it a DIP-8 socket. Ours has turned pins, which are round. The transformer plugs into it, as in the photos of "Build the pickup" |
| An SMA connector, female | A female one has its thread on the outside and a hole in its center. One with a pin in its center is an RP-SMA, which does not go with an SMA cable. Ours has a flange, a flat piece of metal at its base, to solder to. You solder it to the transformer's socket |
| Thin insulated wire | Two short pieces, from the pickup to the shunt's two ends |
| A 50 Ω coax cable, SMA male to BNC male | A male SMA has a nut that turns and a pin in its center. One with a hole there is an RP-SMA |
| A 50 Ω feed-through terminator, BNC | "Feed-through" means a connector at each end: one goes on channel 1, and the cable goes on the other. A plain terminator is a cap with one connector, with no place for the cable |

You can leave the amplifier out: on our fourth board it made the traces bigger on the screen and no
attack faster ("What to buy first"). Our figures in "The SPA through the pickup" and "The CPA
through the pickup" are with it. Without it, add `--volts-per-div 0.02` to the same commands, as
those two sections show. With the amplifier you also need:

- The amplifier, an LNA module with SMA connectors. Ours takes 5 V from its USB-C socket. Its seller
  gives a range of 10 kHz to 3 GHz and a gain of 32 dB.
- An SMA male to male adapter, if the SMA connectors of the transformer and the amplifier are both
  female, as on our amplifier and our earlier pickup.
- A USB-C cable, and a USB hub that does not feed the USB-serial adapter. When we plugged the
  amplifier into the adapter's own hub, the chip reset 3 times out of 6.

The Bus Pirate 6 [29] and the red LED in our photos are only for "Noise on purpose: the LED".

On the board, change only R1, and leave the kit's capacitors where they are. The runs that we print
come from a board with only C1 after R5. An earlier pickup of ours, with its amplifier and earlier
programs of ours, also gave the password and the key on a board with all the kit's capacitors. We
have no run of the pickup without its amplifier on such a board. Put no jumper on JP2, JP8 or JP9,
as "Build the board" says. A plug-in pickup like ours is another way to do it: it carries its own
10 Ω shunt, and it needs receptacles at R1 ("Plug-in shunts") and a hook clip on a jumper wire ("Our
pickup").

The transformer has two coils: the primary goes across the shunt, and the secondary goes to the SMA
connector. The transformer's pins are numbered 1 to 6, and the round dot on its top is at pin 6.
This is where each one goes ("Build the pickup" joins them step by step, with photos and drawings):

| Pin | Goes to |
|---|---|
| 4, one end of the primary | The supply's end of the shunt, through the 100 nF capacitor |
| 6, the other end of the primary | The chip's end of the shunt |
| 3, one end of the secondary | The SMA connector's center pin |
| 1, the other end of the secondary | The SMA connector's shell |
| 2, the middle of the secondary, and 5 | Nothing |

Joined this way, the traces through our amplifier show the chip's work as peaks: we call that the
right way round. With pin 4 on the chip's side and pin 6 on the supply's they show dips, and both
attacks work either way. The capacitor can go at pin 6 in place of pin 4.

### Build the pickup

This is the simplest pickup to make, our earlier one: an eight-pin socket for chips, the
transformer, an SMA connector, the 100 nF capacitor and two thin insulated wires. Build it on the
table, and solder it to the board at the end. Wear your safety glasses from the first step to the
last: you solder, and you cut legs that fly off.

The first photo shows ours on another Notduino, soldered across R1, its 10 Ω shunt: the blue
resistor. Thin wires join the shunt's two ends to the transformer, the white block in the socket.

<p align="center">
  <img src="docs/img/pickup_on_board.jpg" height="300" alt="An earlier pickup across R1">
  <img src="docs/img/pickup_on_board_drawn.png" height="300" alt="The earlier pickup, drawn">
</p>
<p align="center">
  <img src="docs/img/pickup_side.jpg" height="260" alt="The earlier pickup from the side">
  <img src="docs/img/pickup_loose.jpg" height="260" alt="The earlier pickup from below">
</p>
<p align="center">
  <img src="docs/img/pickup_below_drawn.png" height="300" alt="The earlier pickup's pins, drawn">
</p>

The two photos in the middle row show our pickup off the board, from the side and from below. The
100 nF C0G capacitor is the pale part across the socket. One end is on pin 4 of the primary, and the
other on the wire to the shunt. The bottom drawing keeps the pins in their places and simplifies the
wires and the capacitor's place; its numbers are the transformer's. The drawing next to the photo of
the board places each part by what it joins, and neither drawing is to scale. In the photo from
below the capacitor's wire passes close to the SMA connector's center pin. Place yours as the bottom
drawing does, on the side away from the SMA connector.

The photo of the board shows jumpers on JP2, JP8 and JP3: leave yours off.

The kit's board held each part while you soldered it, and here nothing does. So fix the socket to
the table first, legs up as step 1 says, with a small clamp or with tape. Melt a little solder on
each of the two pieces of a joint. Then hold the second piece against the first with the tweezers,
and heat both with the iron until their solder melts together. Take the iron away and hold still
until the solder is hard.

1. Leave the transformer out of the socket until step 6, away from the iron. Turn the socket over,
   legs up, its notch toward you. The two legs next to the notch stay unused. From there up, the
   legs on the left are 3, 2 and 1, and those on the right are 4, 5 and 6, as in the drawing "The
   earlier pickup from below".
2. Cut legs 2 and 5 short. Nothing goes on them.
3. Solder the SMA connector as in the photo from below: its center pin to leg 3, and a corner of its
   shell, the metal body, straight to leg 1, with no wire.
4. Take the insulation off both ends of each wire first. If it is plastic, cut all the way around it
   without cutting the metal, and pull it off. If your wire is enameled, its color is the
   insulation: scrape it off. Then solder one end of the capacitor to leg 4, and one wire to the
   capacitor's other end.
5. Solder the other wire to leg 6. Keep both wires short.
6. Look for solder that joins two legs before the transformer goes in, because its coils join these
   legs too and hide it. With the multimeter on ohms, legs 1, 2 and 3 must read nothing between them
   (many meters show OL), and leg 4 nothing to leg 6. Then turn the socket over and set the
   transformer on the six holes away from the notch. The round dot on its top marks pin 6, and the +
   near it does not: the dot goes at the end away from the notch, on the side away from the SMA
   connector. The transformer's legs can stand wider than the socket, like those of the chip in
   "Build the board": press each row gently on the table first, until it points straight down. Then
   hold the socket by its sides and push the transformer in, with no leg folded under it.
7. Leg 4, leg 6, the capacitor and the two wires must touch nothing of legs 1, 2 and 3 or of the
   connector. Leg 2 counts too: inside the transformer it joins the middle of the same coil as legs
   1 and 3. Check that and each joint:

| One lead on | The other lead on | It should read |
|---|---|---|
| The SMA connector's center pin | Its shell | Close to 0 Ω. It looks like a short circuit and it is right: a coil joins them |
| Leg 4 | Leg 6 | Close to 0 Ω: the other coil |
| Leg 4 | The end of the capacitor soldered to it | Close to 0 Ω |
| The capacitor's other end | The free end of its wire | Close to 0 Ω |
| Leg 6 | The free end of its wire | Close to 0 Ω |
| Leg 6 | The SMA connector's shell | Nothing: many meters show OL |
| The free end of the capacitor's wire | The SMA connector's shell | Nothing |
| The free end of one wire | The free end of the other | Nothing: the capacitor is between them |

Now the board. Unplug every USB cable and take both probes off it: the tip first, then the ground
clip. Take the 10X probe's plug off channel 1 too.

8. Take R1 out as "The probes" does with R5: cut it off with the side cutters and leave its two legs
   standing. Then melt the solder of one leg at a time and pull the leg out with tweezers, never
   before the solder melts. Clear the two holes with desoldering braid, and solder a 10 Ω resistor
   in its place.
9. Find the leg of R1 that reads close to 0 Ω to the T.VCC test point: that is the chip's end.
   Solder the wire of leg 6 to that leg, on top of the board as in the photo, and the capacitor's
   wire to R1's other leg. If you swap them, the trace turns upside down and both attacks still
   work.
10. Measure again. R1 should read about 10 Ω from end to end. Leg 6 should read close to 0 Ω to
    T.VCC, and the end of the capacitor that has the wire close to 0 Ω to R1's other leg. Then
    measure from each leg of R1 to the SMA connector's shell: it should read nothing. Any low
    reading there, even one that climbs, is a contact to find before you go on.

Next, join the cables as "Wire it" says, and run the commands of "The SPA through the pickup". You
can skip the two sections in between, on parts and on plug-in shunts.

### Parts that are not ideal

For the lessons and the pickup no part needs upgrading: both attacks worked with the parts we had.
Some capacitors on our boards are not C0G, and not all our resistors are thin film. We have not
measured what that changes on our bench. What to know about them:

- Ceramic capacitors come in classes. Those of class 2, such as X7R, are made of barium titanate
  [34], [35]. Their value changes with the DC voltage across them and with temperature, while C0G,
  of class 1, barely changes [35]. They are also piezoelectric: a voltage makes them move, and a
  knock or a vibration makes a voltage across them [34], as in a microphone. Murata lists class 2
  for decoupling, the job of C1 to C5, which keep the supply steady, and class 1 for tuning and
  matching [35], jobs where the value must stay put. The 100 nF in series with the transformer's
  primary carries the signal, a job Murata calls coupling and lists for both classes [35]. We used
  C0G there, as "What the pickup needs" asks, and have not tried a class 2 one.
- Thin film resistors add less noise of their own than thick film ones: "Thin film exhibits lower
  noise, beneficial for low-level analog signals" [36].

### Plug-in shunts

To try several shunts on one board, we made them plug in, as a quick hack:

![A plug-in shunt, step by step](docs/img/shunt_plug_steps.jpg)

1. With your safety glasses on, cut the legs off an LED: in our receptacles they hold better than
   the resistor's own legs. Check that they fit yours: ours take legs 0.38 mm to 0.64 mm across
   [30]. Solder one to each leg of the resistor, and keep everything as short as you can.
2. Cover the joints and the body with a resin that sets under ultraviolet light, and set it with a
   UV lamp, so that nothing moves. Do not look into the lamp, and keep the resin off your skin
   until it has set.
3. Write the value on the resin with a permanent marker.
4. Cover the writing with clear tape, and put superglue on the tape, so that isopropyl alcohol, used
   to clean boards, does not wipe the marker off.
5. Ours: 10 Ω, 22 Ω and 51 Ω.
6. Unplug the serial adapter and take the probes off the board. With your safety glasses on, take R1
   out as "The probes" does with R5, and solder a pin receptacle in each of R1's two holes, the
   receptacles of "A second board, with only C1 on its supply". Then put the probes back on. A shunt
   now plugs into R1's place. Swap shunts with the serial adapter unplugged: with R1's place empty,
   VCC loses its feed through the shunt while AVCC keeps the supply, against the data sheet's rule
   that AVCC stays within 0.3 V of VCC [8]. Photo 6 shows a jumper on JP2's pins 2 and 4. Only the
   coax cable of "Less noise: a ground spring or a coax cable" needs it: without that cable, leave
   it off.
7. With a shunt in, plug the serial adapter back in. With the firmware running, put the multimeter
   on DC volts across JP2's pins 1 and 2, R1's two ends, and divide the reading by the shunt's
   value. On our fourth board, at 8 MHz and 3.3 V, ours read 26.13 mV with 10 Ω, 57.10 mV with 22 Ω
   and 128.6 mV with 51 Ω: 2.5 mA to 2.6 mA each time. A reading that wanders, or a current far from
   what your other shunts give, can mean a shunt that does not sit right: unplug the serial adapter,
   push the shunt home, plug the adapter back in and read again.

The receptacles and the extra legs add a little resistance of their own and act a little like a
coil ("The coil"), and a contact that moves will change what you measure. They are fine for
comparing shunts on the bench. For a board you keep, solder the shunt.

### Wire it

Start with the pickup on the board ("Build the pickup") and all the USB cables unplugged. The serial
adapter's wires stay where they are. Three things are left:

1. Put the trigger probe back: its ground clip on GND, then its hook on T.TRIG.
2. Put the 50 Ω terminator on channel 1.
3. Run the coax cable from the terminator to the transformer's SMA connector. With the amplifier,
   screw the amplifier's input onto that connector, through an SMA male to male adapter if both are
   female, and run the cable from its output. Then push the USB-C cable into the amplifier, with the
   cable's other end still unplugged. Only two thin wires hold the pickup, so hold its connector
   still with your fingers while you screw or push something onto it. Tape each cable to the table,
   so that it does not pull on the pickup. Then bend the two wires until nothing else touches the
   board: keep the socket's legs, the SMA connector and all that hangs from it off the board. The
   connector, the metal that hangs from it and legs 1, 2 and 3 become the oscilloscope's ground, and
   on anything but GND they make a short circuit.

The table has every wire, the lessons' too. On the Notduino, the pins come from its schematic [1]:

| From | To |
|---|---|
| The trigger probe's ground clip, with the probe in the oscilloscope's EXT input | GND |
| The trigger probe's tip | PC0: the pin marked 0 on JP3, or the T.TRIG test point (A0 on an Arduino) |
| The USB-serial adapter's TX | JP4 pin 4, RXD, the chip's RX |
| The adapter's RX | JP4 pin 3, TXD, the chip's TX |
| The adapter's GND | JP4 pin 1, GND |
| The adapter's DTR, straight or through the optional 100 nF capacitor ("The serial adapter") | JP4 pin 5, RST, the chip's RESET |
| The adapter's 3.3 V, if it powers the board as on our bench | JP4 pin 2, 3V3 |
| The pickup's primary, with its capacitor | Across the shunt, R1: JP2 pins 1 and 2 are its two ends |
| With no amplifier, the transformer's SMA, by the coax cable | Channel 1, through the 50 Ω terminator |
| The amplifier's input, RFin on ours | The transformer's SMA |
| The amplifier's output, RFout on ours, by the coax cable | Channel 1, through the 50 Ω terminator |
| The other end of the amplifier's USB-C cable, after the check below | A USB hub that does not feed the USB-serial adapter ("What the pickup needs") |
| The oscilloscope's USB port, at the back | The PC |

When everything is joined, and before you plug in any USB cable, check for a short circuit. Set the
multimeter to ohms and put one lead on the shell of the transformer's SMA connector, which becomes
the oscilloscope's ground. Put the other lead on one leg of R1, then on the other: they are JP2's
pins 1 and 2. After a few seconds, neither may read close to 0 Ω. If one does, there is a short
circuit: find it before you plug anything in. Take the coax cable off, and do step 10 of "Build the
pickup" again. If that step finds nothing, look for solder that joins R1's joints to the pads next
to them. See that legs 4 and 6, the capacitor and the bare ends of the two wires touch nothing else
on the board, and that the trigger probe's ground clip touches only GND. If you have to solder, take
the trigger probe off the board first. Then join everything again and repeat the check. On a kit
built as NewAE ships it, the reading can start low and climb while the meter's small current fills
C6, 220 µF between R1's supply end and GND.

With the amplifier, plug in the other end of its USB-C cable only once the amplifier is screwed onto
the transformer's SMA connector and the coax cable onto its output. Never connect or disconnect
either while the amplifier has power: its seller forbids it.

The trigger probe stays as in the lessons: its ground clip on GND only ("The oscilloscope's ground"
says why) and its switch at 1X. If you leave it at 10X by mistake, the oscilloscope still triggers.

Then plug the USB cables in. With the firmware running, T.VCC should read 3.0 V or more ("The
probes" says how to read it).

### The pickup's bench

<p align="center">
  <img src="docs/img/bench_overview.jpg" width="720" alt="The whole bench seen from above">
</p>
<p align="center">
  <img src="docs/img/bench_closeup.jpg" height="400" alt="The target board and the Bus Pirate 6">
  <img src="docs/img/bench_lna.jpg" height="400" alt="The amplifier on the transformer">
</p>

These photos show our bench, and yours needs less: no red clip if you soldered the pickup at R1, no
amplifier if you left it out, no Bus Pirate 6 and no LED.

- The oscilloscope, a Siglent SDS1202X-E [10]. The amplifier's output goes into its channel 1,
  through the small black block (a 50 Ω terminator), and the trigger probe into EXT. A USB cable at
  the back goes to the PC, which sets up the oscilloscope and reads every capture. The
  oscilloscope's screen shows the trigger menu: it takes a capture when the signal at EXT rises
  (Source EXT, Slope Rising). spa.py and cpa.py set channel 1 (or the channel that `--channel`
  names), the time scale and the trigger themselves, and turn the other channel off.
- The purple board is the target, our third Notduino [1]. Its long black chip is an ATmega328P [8],
  with an 8 MHz crystal next to it, the part that sets the speed of the chip's clock. It runs at
  3.3 V and holds the password. The runs below are from our fourth board, which takes the pickup
  in R1's place too.
- The shunt is a 10 Ω resistor, and the pickup is our name for the transformer with its 100 nF
  capacitor. In our plug-in pickup they are one part, held together by epoxy, that plugs in and
  comes out ("Our pickup"). A clip takes the board's VCC to one end of the shunt, and the other end
  feeds the chip's VCC pin, so the current into that pin goes through the shunt. On a Notduino built
  from NewAE's kit, the shunt is R1 and the pickup is soldered across it ("Build the pickup" and
  "Wire it" say where each part goes). In the photos the pickup's two leads are swapped ("Our
  pickup"), so the screen in them shows the chip's work as dips. In the runs below the transformer
  is connected the right way round ("What the pickup needs"), so our traces through it show the
  chip's work as peaks, where the probe shows dips. Either way works: spa.py compares traces with
  each other, and cpa.py's statistics ignore the sign.
- The small green board is the amplifier, the LNA. Its input sits on the transformer's SMA
  connector, a small round connector that screws on, and it makes the transformer's tiny signal
  bigger. A USB-C cable powers it, and the coax cable takes its output to channel 1.
- The black probe is the trigger. It goes from the chip's pin PC0 to the oscilloscope's EXT input,
  with its ground clip on GND.
- The colored wires go to a USB-serial adapter ("Wire it" says where each goes). The PC talks to the
  chip through it, and it also powers the board at 3.3 V. Two of the wires stay unconnected; in the
  photos the end of the orange one lies on the board: keep yours off the board.
- The box with the screen is a Bus Pirate 6 [29]. It blinks a red LED on the board's supply, to make
  the bench noisier on purpose. The LED's long leg (the anode) goes to the board's VCC before the
  shunt, on the end the clip holds, and its short leg to the Bus Pirate's pin IO7. The Bus
  Pirate's GND goes to the board's GND. The Bus Pirate and the red LED are optional (see "Noise on
  purpose: the LED").

The drawing shows how these parts join, from the chip's current to the screen:

![Our pickup's bench, drawn](docs/img/setup_lessons.png)

#### Our pickup

There are two ways to put a pickup on the board. Make yours the first way:

| | Soldered across R1 | Plugged into R1's place, like ours |
|---|---|---|
| Who it is for | You, on the board of the lessons | Us: it comes out, so that we can swap pickups and shunts |
| What is in it | The transformer and the 100 nF capacitor | The same, and a 10 Ω shunt of its own, held together by epoxy, a glue that sets hard |
| R1's place | A 10 Ω resistor stays soldered there | Empty, with receptacles, small sockets that take a part's leads |
| How the chip gets its supply | Through R1, as always | Through the shunt inside the pickup |
| Where it is | "Build the pickup" | The steps below, and the photos right after them |

Never plug a pickup with no shunt of its own into R1's empty place: its capacitor stops the steady
current, and the chip's VCC pin would get no supply.

If you soldered yours, go on to "The SPA through the pickup": the rest of this section is about
ours.

In the bench photos our pickup is the small block under the amplifier's input, where the white case
of its transformer, a T1-1T-X65+, and its SMA connector show. The capacitor and the shunt sit in the
epoxy, on the side of that case where the transformer's pins come out. The pickup has two leads:

- One goes into the R1 receptacle that is joined to T.VCC and to the chip's VCC pin.
- The other is at the capacitor's end of the shunt, and brings the supply in. A clip holds it, and a
  red wire joins the clip to JP2's pin 1, R1's supply end. R1's other receptacle is the same point
  as JP2's pin 1, and it stays empty.

The current into the chip's VCC pin then goes through the shunt in the epoxy. We soldered this
pickup by hand as a rough prototype, to use until rfsnitch's own printed circuit board arrives.

To put in a plug-in pickup like ours:

1. Unplug all the USB cables ("Wire it"). Take the 10X probe off the board and its plug off
   channel 1.
2. Take every jumper off JP2. A jumper is a small plastic cap that joins two pins: one on JP2's
   pins 1 and 2 shorts the shunt, and one on pins 2 and 4 puts the chip's supply on X1 and X2, the
   board's own SMA connectors ("Build the board"). Then take the shunt out of R1's place. On the
   multimeter's ohms range, find the receptacle there that reads close to 0 Ω to the T.VCC test
   point, and plug into it the pickup's lead at the shunt's end away from the capacitor.
3. Find JP2's pin 1: of JP2's pins, only pin 1 reads close to 0 Ω to R1's other receptacle, which
   stays empty. On a board with C6, JP2's GND pins can also read low at first, then climb. Put the
   red wire on pin 1, and the clip on the pickup's other lead, at the capacitor's end.
4. Screw the amplifier onto the transformer's SMA connector, never onto X1 or X2; ours sits on SMA
   adapters screwed between the two, as the photos below show. Put its coax cable on channel 1,
   through the 50 Ω terminator ("Wire it"), with the adapters, the amplifier and the cable away from
   the clip and the board. Tape the amplifier's coax and USB-C cables to the table
   ("Good habits"), so that they do not pull the pickup out of its receptacle.
5. Check that R1's empty receptacle reads about 10 Ω to T.VCC: the red wire and the pickup's shunt.
   Any other reading means a wire in the wrong place or a fault in the pickup.
6. Check that neither R1's empty receptacle nor T.VCC still reads close to 0 Ω to the shell of the
   transformer's SMA connector after a few seconds: a capacitor on the supply can make the reading
   start low ("Wire it"). That shell becomes the oscilloscope's ground, which the trigger probe's
   ground clip joins to GND. So a reading that stays near 0 Ω there is a short circuit, from
   something that carries the board's VCC and touches the shell or GND, or from a fault inside the
   pickup: find it before you plug anything in.
7. Plug the USB cables back in. With the firmware running, the multimeter on DC volts and its black
   lead on GND, T.VCC should read 3.0 V or more ("The probes" says what to do if it reads less).

To take it out, unplug all the USB cables, unscrew the amplifier from the transformer's SMA
connector, take the red wire off JP2 and the pickup out of R1's place, and put a shunt back there:
with R1's place empty, VCC loses its feed through the shunt ("Plug-in shunts"). If the pickup
comes out of its receptacle while the board has power, as ours once did, unplug the serial adapter
at once, then put the pickup back with the steps above.

Connect the amplifier only to the transformer's SMA connector: with a jumper on JP2's pins 2 and 4,
X1 and X2 carry the chip's supply. The transformer's SMA connector, the SMA adapters screwed between
it and the amplifier, and the amplifier itself must not touch the board or the clip, which carries
the board's VCC. Their metal shells and the amplifier's ground become the oscilloscope's ground, and
the secondary, a coil of about 0.2 Ω ("The coil"), joins the connector's center pin to its shell, so
any of them on a point other than GND makes a short circuit ("A ground clip on anything but GND
makes a short circuit").

<p align="center">
  <img src="docs/img/pickup_plugged_in.jpg" height="340" alt="Our plug-in pickup on the board">
  <img src="docs/img/pickup_plugged_in_drawn.png" height="340" alt="How it plugs in, drawn">
</p>
<p align="center">
  <img src="docs/img/pickup_now.jpg" height="260" alt="Our pickup, a clip on its supply lead">
  <img src="docs/img/pickup_epoxy_drawn.png" height="260" alt="The plug-in pickup, drawn">
</p>

At the top, the pickup on our third board, the amplifier above it, and the red clip on one of its
leads. Below, the pickup off the board, with SMA adapters on the transformer's SMA connector and a
green clip, with a red wire, on the lead that takes the supply. Its drawing shows the transformer as
its core and its two coils; the epoxy covers the shunt, the capacitor and the joints. As in the
drawing, the capacitor sits at the end of the shunt that takes the supply. "What the pickup needs"
lets it go on either side of the primary, and says what C0G means. Move the pickup only to another
low-voltage board, at 3.3 V or 5 V and powered through a USB port of a PC, straight or through a USB
hub, as ours is, never to one inside anything that plugs into a wall socket ("A differential probe,
and the pickup", "Good habits"). Check that board as "Probes on a board you did not build" says
before the trigger probe goes on. There the pickup's shunt must be the only path from the supply to
each VCC pin of the chip, and the capacitors between it and the chip come off, as "The usual
changes" says. Its 10 Ω drops 10 mV for each mA the chip draws, so check the chip's VCC with the
pickup in place.

The photos show jumpers on JP2, JP8 and JP9. Leave them all off your board: "Build the board" says
what each joins. They do nothing in the photos, because nothing is plugged into X1, X2 or the 20-pin
connector.

### The SPA through the pickup

Load the password firmware first ("Load the firmware"). The command is the one of the SPA lesson,
run from the `rfsnitch` folder, but without `--probe` and without `--low-pass`.

With no amplifier, the coax cable goes from the transformer's SMA connector straight to channel 1,
through the 50 Ω terminator. The signal is small, so give spa.py and cpa.py a smaller scale, 0.02 V
a division:

```
venv\Scripts\python spa.py --port COM5 --volts-per-div 0.02
```

This is a real run on our fourth board, with the LED off:

```
scope: Siglent Technologies SDS1202X-E over USB (USB0::62701::60986::<serial number>::0::INSTR)
auto offset, probe at +0 V: -0.018 to +0.054 V (-0.017 to +0.045 V at 0.05 and 99.95 %), the larger peaks positive, 3.3 times the others
auto offset: -0.016 V, the window -0.084 to +0.115 V
position 0: 'd' at 34.8 sigma and 33.4 on new captures, M = 1, 6 s
position 1: 'r' at 44.4 sigma and 44.7 on new captures, M = 1, 6 s
position 2: '3' at 34.5 sigma and 34.1 on new captures, M = 1, 6 s
position 3: 'g' at 46.4 sigma and 44.3 on new captures, M = 1, 6 s
position 4: 'c' at 38.8 sigma and 38.5 on new captures, M = 1, 6 s
position 5: 'l' at 41.7 sigma and 41.7 on new captures, M = 1, 6 s
position 6: '4', and the target answered OK, M = 1, 5 s
password: dr3gcl4
271 captures in 40 s
alignment: the captures moved up to 2.13 ns, with a standard deviation of 0.57 ns
```

With the amplifier, leave `--volts-per-div` out:

```
venv\Scripts\python spa.py --port COM5
```

This is a real run on the bench of "The pickup's bench", with the LED off:

```
scope: Siglent Technologies SDS1202X-E over USB (USB0::62701::60986::<serial number>::0::INSTR)
auto offset, probe at +0 V: -0.528 to +0.864 V (-0.496 to +0.848 V at 0.05 and 99.95 %), the larger peaks positive, 2.2 times the others
auto offset: -0.16 V, the window -0.840 to +1.152 V
position 0: 'd' at 34.6 sigma and 35.9 on new captures, M = 1, 6 s
position 1: 'r' at 34.4 sigma and 34.4 on new captures, M = 1, 6 s
position 2: '3' at 38.9 sigma and 37.7 on new captures, M = 1, 6 s
position 3: 'g' at 49.0 sigma and 49.6 on new captures, M = 1, 6 s
position 4: 'c' at 55.1 sigma and 54.1 on new captures, M = 1, 6 s
position 5: 'l' at 39.9 sigma and 41.7 on new captures, M = 1, 6 s
position 6: '4', and the target answered OK, M = 1, 5 s
password: dr3gcl4
271 captures in 40 s
alignment: the captures moved up to 1.44 ns, with a standard deviation of 0.59 ns
```

The first `auto offset` line says `the larger peaks positive`: through the pickup the chip's work
shows as peaks. With the LED blinking at 100 kHz, the same command seven minutes later found the
password at M = 1 too, in 40 s, with the winners 14.5 to 19.7 sigma above the others, against
34.4 to 55.1 with the LED off.

If it does not work through the pickup, look first at the two `auto offset` lines. In the first
line, the two numbers after `probe at +0 V:` are the lowest and the highest point of the signal. In
spa.py's runs on our fourth board at 8 MHz they were about 1.4 V apart with the amplifier, and 61 mV
to 73 mV apart without it. The second line, the one with the window, ends with a warning when
something looks wrong.

- If it warns that the traces span only a few codes, the signal is too small for the scale. With no
  amplifier, check that you gave `--volts-per-div 0.02`. With the amplifier, check that both ends of
  its USB-C cable are in: if the one in the amplifier is loose, unplug all the USB cables, push it
  in, plug them back in and run again. If the warning stays, unplug all the USB cables, check both
  ends of the coax cable, take it off, and do step 10 of "Build the pickup" again with the
  multimeter. Then put the cable back on, check for a short circuit as "Wire it" says, plug the USB
  cables back in and run again.
- If spa.py's output mentions `a larger volts per division`, look at channel 1: the 50 Ω terminator
  must be on it ("The amplifier and the 50 Ω load"). If it is missing, unplug all the USB cables,
  put the terminator on, plug them back in and run again ("Wire it"). If it was already on, go up
  one step: with the amplifier `--volts-per-div 0.5`, one above the 0.2 that spa.py sets without
  `--probe`, and with no amplifier `--volts-per-div 0.05`.
- If M keeps doubling, unplug all the USB cables. Check the coax cable, the terminator and the USB-C
  plug in the amplifier, then plug the USB cables back in and run again. In every run of this README
  through the transformer, with or without an amplifier, M stayed at 1.
- "Setup problems we met" has more of what went wrong on our bench.

Through the pickup and its amplifier the lessons' figures look like this, from captures taken in the
minutes around the run with the amplifier, those of the noise figures with the LED blinking at
100 kHz. With no amplifier the signal is 21 to 22 times smaller ("The setups side by side").

![One capture of the attempt "0"](docs/img/spa_1_one_capture.png)

This is one capture while the chip checks a wrong password, "0". It swings around 0 V because only
the changes in the shunt's voltage get through, made bigger by the amplifier. Our pickup's
transformer is connected the right way round, so the bursts show as peaks here, where the probe
shows dips. That changes nothing for the SPA: it only compares traces with each other.

![Noise: the LED on the same supply](docs/img/spa_2_noise.png)

The top trace is the noisiest of 64 captures with the LED blinking. The middle one is the average of
the 64. The bottom one is the top minus the middle: what is left is the noise, and one peak near
7 µs, when we think the chip starts to send its answer ("Noise, and why we average"). The top two
look alike, because the noise is small next to the chip's bursts. Every 5 µs the noise steps up or
down by about 50 mV to 60 mV at the oscilloscope: that is the LED switching. The LED takes its
current before the shunt, but it makes the supply climb and fall. The chip holds charge like a small
capacitor, so it takes more current through the shunt while the supply climbs and less while it
falls: that current steps each time the LED switches ("The LED's mountains through the CW501").

The LED does not know when the chip works, so its steps fall at a different place in each capture,
while the chip's pattern stays in the same place. Each capture with the LED was 30 mV to 42 mV rms
away from the average, against 12 mV to 27 mV with the LED off, and the noise left in the average of
the 64 was about 5 mV rms.

The LED blinks 100,000 times a second, so it steps every 5 µs and stays put in between: that is
slow. So a filter can take away the slow part and keep the fast part.

![The filter on the same capture](docs/img/spa_3_filter.png)

The steps are gone. The short spikes at each switch and the peak near 7 µs are fast, so the filter
keeps them. After the filter, each capture with the LED was 17 mV to 30 mV rms away from the
average, instead of 30 mV to 42 mV.

Leave `--low-pass` off with the pickup and its amplifier: it saved no captures in the runs below. On
the day of the run above, spa.py ran 16 times through the pickup and its amplifier, 4 times without
the option and 12 with it, half of them with the LED blinking. Each run took 271 captures, the
fewest spa.py takes, so the count cannot tell them apart. With the LED off, the weakest position of
each run stood at 18.4 and 34.4 sigma without the option and at 21.5 to 25.3 with it; with the LED
blinking, at 12.7 and 14.5 against 14.0 to 16.5. cpa.py ran eight times on 1,000 traces without the
option, four of them with the LED blinking, and found the key each time. Over 20 random orders of
each run's traces, the key needed medians of 150 to 250 captures, and 150 to 300 with the filter of
`--low-pass` put on afterwards: the same or more in each run (counted as "How many captures" does).

![The same edge in 16 captures](docs/img/spa_4_align.png)

In 64 captures of the same attempt, the shifts spread over 2.4 ns, with a standard deviation of
0.6 ns. From 4 µs before the trigger to 24 µs after it, the median capture was 12.6 mV rms away
from the average once lined up, instead of 16.6 mV.

Through the pickup too, the right first character parts from the wrong one at 3.5 µs, the wrong
candidates stay near the reference, and each right character shows up 1.25 µs after the one before:

![A wrong and the right first character](docs/img/spa_5_two_attempts.png)

![Each candidate minus the reference](docs/img/spa_6_subtract.png)

![The score of each candidate, first character](docs/img/spa_7_scores_first.png)

"d" scores 15.5 times the average wrong candidate: the figure divides each score by that average, so
15.5 is a ratio.

![The score of each candidate, second character](docs/img/spa_8_scores_second.png)

"dr" wins, at 15.7 times the average wrong one.

![Each right character](docs/img/spa_9_each_character.png)

### The CPA through the pickup

From the `rfsnitch` folder, with the AES firmware on the chip ("Load the AES firmware"):

```
venv\Scripts\python cpa.py --port COM5
```

With no amplifier, add `--volts-per-div 0.02`, as for spa.py. On our fourth board the key then
needed medians of 150 to 200 captures ("The setups side by side").

This is a real run with the amplifier, on the bench of "The pickup's bench", with the LED off:

```
scope: Siglent Technologies SDS1202X-E over USB (USB0::62701::60986::<serial number>::0::INSTR)
auto offset, probe at +0 V: -0.616 to +0.864 V (-0.568 to +0.856 V at 0.05 and 99.95 %), the larger peaks positive, 2.2 times the others
auto offset: -0.16 V, the window -0.840 to +1.152 V
50 traces: 641a936c636c349b340763332da16579 does not check out, 9 s
100 traces: 64723367636c342d343063332d6b6579 checks out, 17 s
byte  guess  peak |r|  best wrong  at (us)
   0     64     0.876       0.481    31.51
   1     72     0.537       0.504    37.79
   2     33     0.693       0.494    64.67
   3     67     0.660       0.521    58.26
   4     63     0.809       0.483    57.39
   5     6c     0.732       0.517    47.88
   6     34     0.608       0.488    36.77
   7     2d     0.493       0.475    47.13
   8     34     0.805       0.517    64.02
   9     30     0.623       0.487    56.00
  10     63     0.867       0.480    51.56
  11     33     0.769       0.532    47.00
  12     2d     0.814       0.491    41.07
  13     6b     0.594       0.500    64.13
  14     65     0.908       0.504    59.68
  15     79     0.845       0.516    46.50
key: 64723367636c342d343063332d6b6579
key as text: dr3gcl4-40c3-key
found with 100 traces in 17 s
alignment: the captures moved up to 9.34 ns, with a standard deviation of 2.17 ns
```

The key came out with 100 traces, in 17 s. The lesson's run through the 10X probe, on our first
board, took 300 traces and 50 s ("Run the CPA yourself"). In each row the right guess (`peak |r|`)
stands above the best of the 255 wrong ones (`best wrong`). The wrong ones look high here, 0.475 to
0.532, because with only 100 traces chance gives every guess more correlation. Byte 7 won by little,
0.493 against 0.475. With the LED blinking at 100 kHz, the same command six minutes later found the
key with 250 traces, in 43 s.

If cpa.py stops at 1,000 traces and no key checks out, do the checks of "The SPA through the pickup"
first: the amplifier's USB-C, the coax cable, the 50 Ω terminator and the pickup's two wires. Then
let it take more traces, with `--traces 10000 --every 100`, as in "Run the attack". If its output
mentions `a larger volts per division`, check the same things as for spa.py.

The CPA lesson's figures look like this through the pickup, from three sets of 1,000 captures taken
in the minutes after the run above, two with the LED off and one with it blinking at 100 kHz:

![One capture of the encryption](docs/img/cpa_1_one_capture.png)

![The power follows the data](docs/img/cpa_2_power_follows_data.png)

Here 1,000 captures, at 31.52 µs, while the trace climbs to a peak: there each 1 bit lifts it about
15 mV, and around the average of their column the dots spread with a standard deviation of 13.4 mV.
With the transformer connected the right way round, more current makes a higher peak here, where
through the probe it makes a deeper dip.

![The correlation of each guess](docs/img/cpa_3_correlation.png)

The right guess reaches +0.85 at 31.52 µs; right after the peak, the trace swings back down, and
there, at 31.60 µs, the right guess reaches -0.62. It reaches +0.77 again at 50.06 µs. The 255 wrong
guesses stay within about 0.28 of zero, and with the 100 traces of the run above the best wrong
guess of byte 0 reached 0.481.

![The largest |r| of each guess](docs/img/cpa_4_guesses.png)

For byte 0 the right guess, 0x64, reaches 0.85, and the best wrong guess, 0xD6, 0.28. The XOR before
the S-box reaches |r| = 0.964 at 8.54 µs, the same as the guess with every bit flipped, and a guess
one bit away 0.69 to 0.86. Guesses further from the right one come close too, at other moments,
each tied with its flipped guess: 0x30 reaches 0.963 at 8.30 µs, 0x02 0.92 at 8.05 µs and 0x55 0.90
at 9.14 µs. Brier et al. describe such guesses for this same step of AES [7]. Where plaintext[0]
takes turns on the same wires with a byte that never changes, the current follows the number of bits
in which the two differ, and the guess equal to that byte predicts exactly that number. Here we
think those bytes are the key's addresses in memory: the chip reads key byte 0 from 0x0254 and key
byte 1 from 0x0255. 0x02 and 0x55 are bytes of those addresses, and 0x30 is 0x64 XOR 0x54: it
predicts in how many bits the XOR's result differs from 0x54. For plaintext bytes 1 and 2, the guess
that stands out while the chip reads the next key byte is 0x56 and then 0x57, one address further
each time.

![When each byte leaks](docs/img/cpa_5_each_byte.png)

The peaks run from 0.37 for byte 1 to 0.88 for byte 14. Cut at 44 µs, right after the lookups, the
same captures gave no key: bytes 3, 7, 11 and 15 were still wrong. Byte 1 leaks least: with all
1,000 captures, its right guess reaches 0.37, and the best wrong guess 0.28.

![How many captures it takes](docs/img/cpa_6_how_many.png)

How many captures the attack needs depends on luck, on which captures come first. So we captured
three sets of 1,000, two with the LED off and one with it blinking at 100 kHz, and ran cpa.py's
attack on each set 20 times, each time with the captures in a new random order. Each line of the
figure is the average, over the 20 orders, of how many key bytes were right: it reaches 16 only when
every order has the whole key. Most bytes come out quickly: with 100 captures, about 15 of the 16
were right with the LED off.

For the whole key, cpa.py needed a median of 150 captures in the first set with the LED off, from
100 to 300 depending on the order. The second set needed 200, from 100 to 250, and the set with the
LED blinking 325, from 150 to 600. In the bench run with the LED blinking, byte 1, the second byte
(they are counted from 0), was the last to come out, at 250 captures; in the run with the LED off,
the six bytes still wrong at 50 captures were all right at 100. The 20 orders shuffle the same 1,000
captures, so they share that set's noise: a new run brings new noise, and can need more captures
than any of them. It can need fewer too: the same day, through the same pickup and amplifier, four
cpa.py runs of 1,000 captures with the LED blinking and four with it off all needed medians of 150
to 250 ("The setups side by side").

The LED's noise is mostly slow, and the filter takes most of it away (see "The filter"). With the
LED blinking, a typical capture, the median one, was 42.9 mV rms away from the average once lined up
and 31.5 mV after the filter, against 29.0 mV and 27.4 mV with the LED off. The dashed lines are the
first set with the LED off and the set with the LED blinking, as they came, with `--raw`, which
leaves out both the alignment and the filter. With the LED blinking, the median rose to 500 captures
(250 to 950 depending on the order), and at 100 captures about 9 bytes were right instead of 14.
With the LED off, the first set needed a median of 150 against 300 with `--raw`, and the second 200
against 350. At 250 MSa/s a sample is 4 ns. To line up, the captures moved by up to 7.7 ns in the
first set with the LED off, 7.3 ns in the second and 9.2 ns with the LED blinking. The trigger edge
falling between two samples explains a shift of up to one sample, 4 ns (see "Lining up the
captures"); we have not measured where the rest comes from.

![The place of the right guess](docs/img/cpa_7_pge.png)

The figure follows the 16 key bytes in the first set with the LED off and in the set with the LED
blinking, with the captures in the order they were taken. We worked the places out every 10 captures
up to 100, every 25 up to 200 and every 50 up to 1,000. With 10 captures, the right guesses are
anywhere in the list: their places average 138.5 with the LED off and 125.7 with the LED blinking,
against the 127.5 that random guesses would average (halfway between places 0 and 255). With few
captures, a place jumps around by chance, then the places fall. Byte 1 is the slowest in both sets.
With the LED off, it is at 0 from 300 captures on. With the LED blinking it reaches 0 at 450, slips
back to place 1 at 500, too little to see in the figure, and is at 0 again from 550 on.

### The setups side by side

On our fourth board ("Experiments with the probe") we measured one chip eight ways, with the LED of
"Noise on purpose: the LED" off and blinking at 100 kHz. Before these runs our multimeter read
3.29 V at T.+3.3V, where the supply comes in, and 3.15 V at JP2's pin 1, after R5: 0.14 V across R5,
close to the 0.13 V that the kit's 51 Ω takes at the chip's 2.5 mA to 2.6 mA. R1's receptacles held
the plug-in 10 Ω shunt ("Plug-in shunts") or our pickup with its own 10 Ω ("Our pickup"), so all
eight ran on a 10 Ω shunt. JP2 had no jumper: X1 got T.VCC's changes through the 100 nF C0G
capacitor under JP2. The chip ran the firmware of the lessons at 8 MHz and 3.3 V, with the trigger
probe as in the lessons. The eight ways, and the options each took:

| | What measures the chip | Channel 1 | Options of spa.py and cpa.py |
|---|---|---|---|
| 10X probe, long clip | The probe of the lessons, its hook on JP2's pin 2, which joins T.VCC, and its long ground clip on the GND test point next to the RST button | 1 MΩ | `--probe` |
| 10X probe, spring | The same probe on JP2's pin 2, its ground spring on a GND pin of JP2 | 1 MΩ | `--probe` |
| Coax cable from X1 | A coax cable from X1, with no amplifier | 1 MΩ, no terminator | `--coax`, with `--volts-per-div 0.05` while the LED blinked |
| CW502 on X1 | NewAE's CW502 amplifier on X1 ("NewAE's CW502 amplifier", below) | Through the 50 Ω terminator | none |
| Pickup alone | Our pickup with no amplifier ("The pickup with no amplifier") | Through the 50 Ω terminator | `--volts-per-div 0.02` |
| Pickup and 32 dB module | Our pickup and its amplifier ("What the pickup needs") | Through the 50 Ω terminator | none |
| Pickup and CW502 | Our pickup and the CW502 | Through the 50 Ω terminator | `--volts-per-div 0.05` |
| CW501 | NewAE's CW501 on JP2's pins 1 and 2 ("A differential probe: NewAE's CW501") | 1 MΩ, no terminator | none |

The first four measure T.VCC against GND, as the probe of the lessons does, and the setup with the
CW502 on X1 is the case in "The transformer" where a capacitor alone feeds the amplifier. The last
four measure the voltage across the shunt. We set up the eight in this order: the 10X probe with its
long clip and with its spring, the CW501, the CW502 on X1, the coax cable, then the pickup with its
module, with the CW502 and alone. Then we set them up again in the reverse order, so that a change
that builds up slowly on the bench would fall on all of them alike. The pickup alone, last in one
pass and first in the next, stayed in place for both. The two passes took 33.5 hours. At each setup,
with the LED off and with it blinking, we took 64 captures of the wrong password "0", ran spa.py
once without `--low-pass` and three times with it, and ran cpa.py twice with
`--traces 1000 --every 1000`, so that it took 1,000 captures and then attacked once. With the long
clip, spa.py without `--low-pass` ran in the first pass only. Through the pickup, spa.py stopped
twice because the trigger probe was loose, and cpa.py once when a USB hub lost its connection to the
PC. We ran each of those setups again from its start and count only the new runs ("Setup problems we
met").

The signal over noise is the one in "What the probe sees", one number for each pass: the height of
the average of the 64 captures, from its lowest to its highest point, divided by the rms distance of
a typical capture from that average. Both are from 2.6 µs to 8 µs after the trigger, after spa.py's
filter, with the captures lined up with their average. For this password spa.py takes at least 271
captures, M = 1 at every position ("Run the SPA yourself"), and each run of 271 took 40 s to 42 s.
Since 271 does not show how much a run had to spare, for those runs the tables give the first sigma
of each position line, the leader's, from the lowest to the highest in the runs of the cell. For the
CPA we counted how many of each run's 1,000 captures cpa.py would have needed with its default of an
attack every 50 captures, as "How many captures" does: the median over 20 random orders of the
captures, one median a run, and no key where half the orders or more never found it. Another 20
orders can move a median by 50 captures, and one above 400 by 100 or more. The last column counts
the same after the low-pass filter of `--low-pass`, put on the captures afterwards. In the long
clip's cells, what comes before "then" is its first pass, and what follows it the second.

| LED off | Signal over noise | spa.py, captures | spa.py `--low-pass`, captures | cpa.py, captures for the key | Low-pass afterwards |
|---|---|---|---|---|---|
| 10X probe, long clip | 18 and 8 | 2,271, first pass only | 807 to 1,041, then 2,431 to 5,078 | 400 and 400, then no key | 250 and 300, then 350 and 600 |
| 10X probe, spring | 31 and 30 | 579 and 581 | 271 to 811 | 200 to 225 | 200 to 225 |
| Coax cable from X1 | 54 and 53 | 271 each, 9.0 to 13.5 sigma | 271 each, 25.4 to 51.6 sigma | 100 to 150 | 150 each |
| CW502 on X1 | 72 and 71 | 271 each, 33.6 to 59.2 sigma | 271 each, 23.8 to 48.5 sigma | 100 to 150 | 150 to 175 |
| Pickup alone | 71 and 72 | 271 each, 34.5 to 47.2 sigma | 271 each, 23.1 to 56.3 sigma | 150 to 200 | 150 to 225 |
| Pickup and 32 dB module | 72 and 66 | 271 each, 18.4 to 55.1 sigma | 271 each, 21.5 to 44.1 sigma | 150 to 250 | 200 to 250 |
| Pickup and CW502 | 65 and 58 | 271 each, 13.9 to 39.1 sigma | 271 each, 23.8 to 40.8 sigma | 150 to 200 | 150 to 250 |
| CW501 | 70 and 69 | 271 each, 30.5 to 58.5 sigma | 271 each, 22.7 to 40.3 sigma | 100 to 150 | 150 each |

| LED at 100 kHz | Signal over noise | spa.py, captures | spa.py `--low-pass`, captures | cpa.py, captures for the key | Low-pass afterwards |
|---|---|---|---|---|---|
| 10X probe, long clip | 15 and 8 | 2,427, first pass only | 961 to 1,382, then 3,743 to 4,445 | 625 and 675, then no key | 475 and 600, then 450 and no key |
| 10X probe, spring | 23 and 21 | 501 and 1,195 | 1,043 to 1,197 | 300 to 350 | 350 to 400 |
| Coax cable from X1 | 28 and 28 | 501 and 579 | 503 to 579 | 200 each | 300 to 325 |
| CW502 on X1 | 13 and 13 | no password in 20 minutes, twice | 1,959 to 4,283 | 775 and 800, no key in the other two | 875 and 675, no key in the other two |
| Pickup alone | 61 and 62 | 271 each, 18.1 to 26.5 sigma | 271 each, 15.7 to 29.4 sigma | 150 each | 150 each |
| Pickup and 32 dB module | 57 and 50 | 271 each, 12.7 to 23.0 sigma | 271 each, 14.0 to 29.4 sigma | 150 to 250 | 150 to 300 |
| Pickup and CW502 | 51 and 49 | 271 each, 12.7 to 20.0 sigma | 271 each, 12.6 to 27.6 sigma | 200 to 225 | 250 each |
| CW501 | 48 and 51 | 271 each, 14.6 to 20.8 sigma | 271 each, 15.7 to 29.9 sigma | 150 each | 150 to 175 |

With the LED off, every way but the 10X probe found the password in 271 captures in every run, with
and without `--low-pass`, at a signal over noise of 53 to 72. The 10X probe needed more: with its
long clip 2,271 captures without `--low-pass` and 807 to 5,078 with it, and with its spring 579 and
581 without it and 271 to 811 with it. At JP2's pin 2 the probe saw about as much signal as the
coax cable at X1, 64 mV to 80 mV peak to peak against 69 mV and 71 mV, with more noise in each
capture, 2.1 mV to 8.8 mV rms against 1.3 mV. It divides the chip's signal by 10 before the
oscilloscope adds its own noise, and its long clip picks up radio ("What the probe sees", "Less
noise: a ground spring or a coax cable"). With the spring, most of its noise was the oscilloscope's
own, at the 0.1 V a division that `--probe` sets. At 0.05 V the oscilloscope adds half as much noise
or less, but in a run on our first board a few samples clipped at that scale, and we have not run
these rows with it. Through the coax cable, spa.py's sigmas were 9.0 to 13.5 without `--low-pass`
and 25.4 to 51.6 with it.

With the LED blinking, the four across the shunt still found the password in 271 captures in every
run, at a signal over noise of 48 to 62. The four against GND, at 8 to 28, all needed more: the coax
cable took 501 to 579 captures, at M = 2; the 10X probe, 501 to 4,445; and the CW502 on X1, 1,959 to
4,283 with `--low-pass`. Without it, each of the CW502's two runs on X1 had found five of the seven
characters, at M = 32, when our limit of 20 minutes stopped it. The LED moves the whole supply
("What the LED does"). A way against GND sees that movement itself, and one across the shunt only
the current that the movement drives through the shunt ("The LED's mountains through the CW501").
Behind the pickup, the same CW502 stayed at 271 captures. On X1 we think the LED's wave also took
the CW502 to its limit. With the LED blinking, the signal through it came out 31 % smaller than with
the LED off, against 4 % to 11 % for the other ways. The chip's peaks through it were about a third
smaller at the top and the bottom of the LED's wave than in its middle, while through the other ways
they kept their size. The coax cable ran at 0.05 V a division with the LED blinking, since at
`--coax`'s 0.02 V a division the LED's wave went past the edges of channel 1's window. The 0.05 V
scale adds more of the oscilloscope's own noise ("A bigger shunt: more signal, and more noise").

Another filter would probably close the gap for the coax cable. spa.py's high-pass filter starts at
0.5 MHz and leaves some of the LED's movement in: about 1.5 mV rms under 1 MHz in a typical capture
through the cable, against 0.1 mV with the LED off. In a simulation of spa.py with `--low-pass` on
the noise of each pass's 64 captures, the medians were 579 and 541 captures, close to the real runs.
With a high-pass filter from 1 MHz, every simulated run took 271. We have not tried that filter on
the bench.

With all 1,000 captures, cpa.py found the key in 58 of its 64 runs: not in the four runs of the
long clip's second pass, and not in two of the four runs of the CW502 on X1 with the LED blinking.
Each run took 159 s to 164 s. By the medians of 20 orders, with an attack every 50 captures, the
coax cable, the CW501 and the CW502 on X1 needed 100 to 150 captures with the LED off; the pickup,
alone and with each amplifier, 150 to 250; the spring 200 to 225; and the long clip 400 and 400 in
its first pass. With the LED blinking, the ways across the shunt needed 150 to 250, the coax cable
200, the spring 300 to 350, the long clip 625 and 675 in its first pass, and the CW502 on X1 needed
775 and 800 in its two runs with a key. Put on afterwards, the low-pass filter cut the long clip's
first pass by 100 to 150 captures in three of its four runs, made no clear difference in the fourth,
and gave its second pass the key in three of its four runs, with 350 to 600. In the 54 runs of the
other ways that found the key, it made cpa.py need more captures in 29, fewer in 2 and as many in
23, from 125 fewer to 125 more.

The signal over noise alone does not set the number of captures for the key. With the LED off, the
coax cable, at 54 and 53, needed 100 to 150, and the pickup with its module, at 72 and 66, 150
to 250. A CPA depends on another number, which the books on side channels call the SNR, the
signal-to-noise ratio: at one moment of the trace, the variance (the square of the standard
deviation) that the attacked byte causes, over the variance of everything else. cpa.py predicts only
the count of 1 bits, so it uses only the part of the byte's variance that follows the count. The
right guess's r gives that part over all the rest, as r² / (1 - r²). The whole key usually waits for
the byte that leaks least, byte 1 through both: its ratio was 0.25 to 0.29 through the cable, and
0.13 to 0.20 through the pickup and its module. Of the other 15 bytes, seven had a higher ratio
through the pickup in every run, three through the cable, and in five the runs overlap.

Behind the pickup, an amplifier made the signal and the noise bigger by about the same factor. With
the LED off, the 32 dB module made the signal 21 to 22 times bigger and the noise 22 to 23 times,
and the CW502 the signal 5.2 to 5.3 times and the noise 5.7 to 6.5 times, so the signal over noise
stayed at 58 to 72 with or without an amplifier. With the LED off and without `--low-pass`, the
lowest position of the pickup alone stood at 34.5 sigma, against 18.4 with the module and 13.9 with
the CW502; with `--low-pass` the three gave 21.5 to 56.3 sigma.

Each setup went on the board twice, the pickup alone once, too few times to rank setups that came
out close, and the two passes show how far the runs moved. They moved most with the long clip: with
the same probe, clip and pin, the second pass took 2,431 to 5,078 captures with `--low-pass` where
the first took 807 to 1,041. The second pass's captures, as they came, carried twice the first
pass's FM band, 9.3 mV against 4.5 mV rms, and none of its four cpa.py runs found the key with 1,000
captures. `--low-pass` takes almost all of the FM band out of what spa.py scores ("The filter").
What still slowed spa.py, we think, were bursts of noise, most of them at about 2.8 MHz and about
3 µs long, which `--low-pass` lets through. With the LED off, after both filters, 13 of the 64
captures of the first pass strayed more than 10 mV from their average at some moment, by up to
28.5 mV, and 19 of the second's, by up to 49.8 mV. With the ground spring, 11 and 12 did, by up to
20 mV; through the coax cable and the pickup alone, none did. We ran a simulation of spa.py on the
noise of the long clip's captures, 200 runs for each pass: the first pass took 271 to 1,388
captures, with a median of 581, and the second 1,881 to 5,104, with a median of 2,433. Without the
captures that strayed, every run took 271. We do not know where the bursts come from.

With the LED off and without `--low-pass`, the sigmas through both amplifiers came out lower in the
second pass too, the module's 18.4 to 33.3 against 34.4 to 55.1 and the CW502's 13.9 to 18.4 against
17.7 to 39.1, while those of the pickup alone, which stayed in place, held at 34.5 to 47.2. The
strongest peak of the FM band did that, the station at 87.8 MHz ("What the probe sees"): one capture
of these runs carried 9.1 mV rms of it through the module in the second pass, against 3.9 mV in the
first, and 3.0 mV against 2.0 mV through the CW502. With that peak taken out of the averages that
spa.py saved, and also with `--low-pass`, the two passes came out alike.

After the second pass, the same morning, we measured the same board and chip through the coax cable
from X1 with 10 Ω, 22 Ω and 51 Ω shunts, and through our pickup three ways, alone, with the 10 dB
attenuator before its module and with the module alone, all with the LED taken out. "A bigger shunt:
more signal, and more noise" and "The pickup with no amplifier" have those runs.

### NewAE's CW502 amplifier

NewAE's CW502 is a small amplifier board, an LNA with two SMA connectors, one in and one out, made
to connect a probe such as their H-field probe to a ChipWhisperer, an oscilloscope or a spectrum
analyzer [37]. Its input is AC coupled, and NewAE's page says that it can also amplify the signal
of a shunt for an oscilloscope [37]. It takes 3.0 V to 3.6 V, from the CW503 supply of "The CW501
and its supply" or from a lab supply [37]. Its amplifier is NXP's BGA2801, with about 20 dB of gain,
ten times in voltage, and its schematic puts a 100 nF capacitor in series with its input and another
with its output [37]. NewAE's plot of its gain starts at 17.4 dB at 0.1 MHz and reaches 21.2 dB at
40 MHz [37]. With the CW502 behind our pickup, in place of the 32 dB module and into the 50 Ω
terminator, we swept tones on our fourth board as in "A tone on the supply, from 0.1 MHz to 30 MHz".
The CW502's gain was 16.6 dB at 0.1 MHz and 17.3 dB to 17.9 dB, 7.3 to 7.8 times, from 5 MHz to
10 MHz, where the module gave 31 to 32 times.

Two limits of the BGA2801 matter here. Its input takes at most +10 dBm (dBm is a power in decibels
relative to 1 mW: +10 dBm is 10 mW), about 1 V peak for a sine into 50 Ω [38]. Its gain falls by
1 dB once the input reaches about -20 dBm, about 63 mV peak to peak, at the frequencies its data
sheet gives, 250 MHz and above [38]. Our pickup alone put 63 mV to 73 mV peak to peak into the 50 Ω
terminator, by the first `auto offset` lines of its runs in "The setups side by side", its larger
peaks 3.0 to 3.4 times the others. Through the pickup and the CW502 those lines went up to about
+0.20 V, and the larger peaks stood only 1.9 to 2.1 times the others, so we think the CW502
flattened their tops, as the 32 dB module did ("The amplifier and the 50 Ω load"). On the chip's
signal, from its lowest to its highest point, both came out below their gains on the tones: the
CW502 gave 5.2 to 5.3 times the signal of the pickup alone, and the module 21 to 22 times ("The
setups side by side"). Behind the pickup, the attacks through the CW502 still found the password and
the key in every run.

Behind the pickup no steady voltage reaches the CW502, and at power-on the transformer let through
at most 72 mV into 50 Ω on our third board ("What the transformer keeps away from the amplifier").
If the CW501 sits on JP2, take it off first: it needs the CW503 on before the board ("The CW501 and
its supply"). Then put the pickup back on the board. With all the USB cables and the CW503
unplugged, screw the CW502 onto the transformer's SMA, through an SMA male to male adapter if both
are female ("What the pickup needs"), and its output onto channel 1 by the coax cable, through the
50 Ω terminator. Join the CW502 to one of the CW503's 6-pin sockets with a six-wire flat cable.
Check for a short circuit as "Wire it" says, then plug in the CW503 and the USB cables. Unplug them
all before you take a cable off.

On X1 the CW502 gets every jump of T.VCC through the 100 nF under JP2 of our fourth board
("Experiments with the probe"), the power-on's too. Through a 100 nF capacitor alone, a power-on of
our third board put up to 820 mV into 50 Ω ("What the transformer keeps away from the amplifier"),
close to the limit above. With nothing on X1 the capacitor under JP2 does not charge, so X1 follows
T.VCC up to about 3.1 V, and the CW502's input would take that jump when you screw it on (our
reckoning, not measured). Step 1 below comes from the same reckoning, and we have not tried the
resistor. The steps are for a board with that capacitor under JP2, which the kit does not have, and
with no jumper on JP2's pins 2 and 4: with the jumper X1 stays at T.VCC's 3.1 V, and step 1 cannot
bring it down. If the CW501 sits on JP2, take it off first, as "The CW501 and its supply" says: in
step 2 the board runs with the CW503 unplugged, and that may damage the CW501 for good. Then, with
the board running:

1. Put a 10 kΩ resistor across JP2's pins 4 and 6, X1's side of the capacitor and GND, for 5 s.
   Through it the capacitor under JP2 charges to T.VCC's voltage within a few milliseconds, and
   X1 comes down to 0 V. By our reckoning the resistor lowers T.VCC by about 0.02 V meanwhile, where
   a 50 Ω load would pull T.VCC under 2.5 V for several microseconds. Take the resistor off.
2. If the coax cable is on the 32 dB module, first unplug the module's USB-C cable from the hub,
   then take the coax cable off the module ("Wire it"). With the CW503 unplugged, screw the CW502
   onto X1, through an SMA male to male adapter if both are female ("What the pickup needs"), and
   its output onto channel 1 by the coax cable, through the 50 Ω terminator. Join the CW502 to the
   CW503 with the six-wire flat cable.
3. Plug in the CW503.

To stop, unplug the CW503, take the CW502 off X1, and only then switch the board off: the board
must not power up or down with the CW502 on X1. Keep the 32 dB module off X1, as "Our pickup" says:
its seller gives no limit for its input.

### What to buy first

Start with the 10X probe of "You need" on the kit's 51 Ω shunt: the lessons need nothing more. After
it, the pickup with no amplifier: a T1-1T-X65+, an eight-pin socket for it, a 100 nF C0G capacitor,
a 10 Ω resistor for R1, an SMA connector, thin insulated wire, a coax cable from SMA male to BNC
male and a 50 Ω feed-through terminator ("What the pickup needs", "The pickup with no amplifier").
On our fourth board, where every way had a 10 Ω shunt, it did about as well as the best ways with
the LED off: the same 271 captures in spa.py, and 150 to 200 in cpa.py against 100 to 150. With the
LED blinking it kept spa.py at 271 captures, where every way against GND needed 501 or more. With a
filter that takes out more of the slow noise than spa.py's, the coax cable may need only 271 too
("The setups side by side"). That board has only C1 on its supply after R5. On our first board,
built as the kit ships, the LED barely changed the probe's captures ("Noise on purpose: the LED"),
and none of our tables compares the ways on such a board. Way by way, from the tables above:

- With the LED off, the 10X probe with its long clip was the slowest way on 10 Ω. On our fourth
  board, with the LED off, the lessons' `spa.py --probe --low-pass` with the long clip took 271 to
  1,201 captures in ten runs with 10 Ω and 271 to 579 in ten with 51 Ω. With the LED blinking, it
  took 846 to 1,386 in ten more with 10 Ω and 271 to 579 in ten with 51 Ω, five of them at 271
  ("Setup problems we met"): keep the kit's 51 Ω for the probe.
- With the LED off, spa.py with `--low-pass` took 271 to 811 captures through the ground spring,
  against 807 to 5,078 through the long clip, and cpa.py 200 to 225, against 400 and 400 in the long
  clip's first pass and no key in its second. With the LED blinking, spa.py with `--low-pass` still
  took 1,043 to 1,197 captures through the spring.
- With the LED off, the coax cable gave 271 captures in every spa.py run of the tables and the key
  with 100 to 150 captures. After the second pass, with the LED taken out, its two runs on 10 Ω
  without `--low-pass` climbed to M = 2 and took 425 and 540 captures ("A bigger shunt: more signal,
  and more noise"). With the LED blinking, spa.py went to M = 2, 501 to 579 captures, and cpa.py
  needed 200. On a kit as NewAE ships it, the cable needs a jumper on JP2's pins 2 and 4 ("Less
  noise: a ground spring or a coax cable").
- The pickup alone gave 271 captures in every spa.py run and the key with 150 to 200 captures, with
  the LED off and blinking.
- An amplifier behind the pickup, the 32 dB module or the CW502, made the traces bigger on the
  screen and their noise with them, and no attack faster.
- The CW501, on the plug-in 10 Ω shunt, took 271 captures in every spa.py run, as the pickup alone
  did, and 100 to 150 for the key. It needs its CW503 supply and its power order ("The CW501 and its
  supply").
- The CW502 on X1 did as well as the best ways with the LED off. With the LED blinking it took 1,959
  to 4,283 captures in spa.py with `--low-pass`, and its captures gave the key in two of four runs.
  We put it on X1 only through the 100 nF under JP2 of our fourth board. On a kit as NewAE ships
  it, X1 gets T.VCC only through the jumper on JP2's pins 2 and 4, and "NewAE's CW502 amplifier"
  says to put no jumper there for it. It needs 3.0 V to 3.6 V, from the CW503 or from a lab supply.

## At 16 MHz and 5 V, as on an Arduino UNO

The Arduino UNO is a well-known board for learning electronics. The UNO R3 carries the same chip as
our board, the ATmega328P, and runs it faster and from a higher voltage: 16 MHz and 5 V. (The UNO R4
has another chip.) Do the attacks still work there? On our fourth board, with a 16 MHz crystal and
5 V, they did: every run found the password or the key.

You can read this part without doing it: the lessons and the pickup need only 8 MHz and 3.3 V. To do
this part, you need a 16 MHz crystal and a 4.7 Ω shunt, a size that we have not tried ("What
changes"). The section "The pickup with no amplifier", below, also has our runs at 8 MHz and 3.3 V.
**At 5 V a Notduino as the kit builds it goes past a limit of the chip's data sheet, and past it the
chip may be damaged for good** ("What changes"). All our runs at 5 V went past it. The chip of our
fourth board survived, but that is one chip.

If you have an Arduino UNO, it cannot take the Notduino's place as it is: it has no shunt. "An
Arduino UNO clone with the ATmega328P in TQFP-32", in "To do: real targets", says how to fit one to
a clone. We have not run this repository's spa.py and cpa.py on an UNO.

We ran both attacks on our fourth board at 8 MHz and 3.3 V. Then we gave it a 16 MHz crystal and
5 V, and ran them again with the 16 MHz builds. We measured:

- through the coax cable from X1, with shunts of 10, 22 and 51 Ω;
- through the pickup, with and without its amplifier;
- through a 10X probe, at 16 MHz only, with the 22 Ω and the 10 Ω shunts.

Each setup ran spa.py four times and cpa.py four times: without `--low-pass`, with it twice, then
without it again. Each cpa.py run took 1,000 captures and attacked once, at the end
(`--traces 1000 --every 1000`). On that board a 100 nF capacitor under JP2 ("Experiments with the
probe") replaces the jumper of "Less noise: a ground spring or a coax cable", so the cable gets
T.VCC's changes and none of its steady voltage. The LED of "Noise on purpose: the LED" was off in
every run, and we did not try it at 5 V. The red LED lit in the photos is the board's power LED.

### What changes

- The crystal: a 16 MHz crystal at Q1 in place of the 8 MHz one. If your pickup is on the board, or
  the CW502 on X1, take it off first, as step 1 of "Set it up" says. Unplug the serial adapter and
  take the probes off the board. With your safety glasses on, desolder the old crystal and solder in
  the new one, or pin receptacles as on our second and fourth boards (a photo in "Noise on purpose:
  the LED" shows the second's), so that a crystal plugs in and out. Then put the probes back on. The
  fuses of "A new chip" suit both: lfuse 0xFF runs the chip from a crystal of 8 MHz to 16 MHz, and
  the 22 pF at C8 and C9 stay, since 12 pF to 22 pF suit both [8].
- The supply: 5 V. At 16 MHz the chip needs 3.8 V or more ("The shunt's size"), and 3.3 V is already
  below that. First fit a 4.7 Ω shunt (steps 1 to 6 of "Plug-in shunts"): at 5 V the kit's 51 Ω, our
  22 Ω and even our 10 Ω take too much, as the paragraph after this list says. Then, with the
  adapter unplugged, move the jumper inside its case from 3V3 to the pair next to it marked 5V0
  ("The serial adapter"), and move it back the same way before you go back to 8 MHz. On 5V0 the
  adapter feeds the board 5 V through JP4 pin 2, marked 3V3 on the board, and its TX and DTR pins
  swing to 5 V too. With 5 V on the board, leave its 20-pin connector empty ("A new chip").
- The firmware: `password_16mhz.hex` and `aes_16mhz.hex`. Each build talks at 38400 baud only on the
  crystal it was made for.
- The bootloader: optiboot is built for 16 MHz and 115200 baud [19], so at 16 MHz avrdude reaches it
  at 115200, as on an Arduino UNO. Plug the adapter back in, and in the command of "Load the
  firmware" put `-b 115200` and `password_16mhz.hex`. With no bootloader, use the USBasp command of
  "Load the firmware" with `password_16mhz.hex`: its lfuse suits both crystals.

No pin of the chip but RESET may see more than its supply plus 0.5 V, and RESET takes up to 13 V:
these are absolute maximum ratings, and past them, the data sheet warns, the chip may be damaged for
good [8]. So DTR's 5 V on RESET does no harm. But at 5 V the adapter's TX pin, which feeds the
chip's RX, sits at the 5 V of its supply pin, while the chip's VCC gets less: R5, 51 Ω as in the
kit, and the shunt each take a share. And AVCC, fed from R1's supply end ("The board"), sits above
VCC by what the shunt takes, and must stay within 0.3 V of VCC [8]. So at 5 V use a 4.7 Ω shunt. On
our fourth board, where our readings fit 51 Ω at R5, the 10 Ω shunt left T.VCC 0.52 V below JP4
pin 2, a little past the 0.5 V rule: 0.08 V across the shunt, and 0.44 V across R5 and the contacts.
By our reckoning a 4.7 Ω shunt would leave T.VCC about 0.48 V below JP4 pin 2 on average, just
inside the rule, and by the model of "A bigger shunt: more signal, and more noise" it would give
about three quarters of the 10 Ω's signal; we have not tried it. That margin is our chip's: R5 and
the contacts alone take 0.44 V, so a chip that draws about 5 % more current than ours goes past the
rule even with the 4.7 Ω, and the data sheet's plots of the supply current give a typical chip about
7 % more than ours at 16 MHz [8]. Each jump of the chip's current would still take T.VCC past the
rule for a moment: with the 10 Ω at 16 MHz, T.VCC dipped more than 0.1 V below its average in our
captures. All our runs at 5 V went past the rule, those with the 10 Ω a little and those with the
pickup and with the 22 Ω and 51 Ω shunts further (the readings below). We ran them that way to
compare the setups, knowing that we risked the chip. With the kit's 51 Ω shunt in place, writing a
chip with the USBasp also goes past the rule, for a few milliseconds each time the chip writes its
flash or a fuse ("A new chip"). The USBasp's pins swing to 5 V, while the chip's supply comes
through R5 and the shunt, and during a write the chip takes about 7.5 mA, by the data sheet's
typical plot [8]. By our reckoning VCC then falls about 0.6 V below those pins on a kit as NewAE
ships it, and about 0.8 V with only C1 on the supply. It also falls about 0.4 V below AVCC, past the
0.3 V too. The chips of our first two boards were written that way, and both ran the two attacks
afterwards. A jumper on JP2's pins 1 and 2 during the write would short the shunt. By the same
reckoning VCC would then stay inside both limits, about 0.2 V below the USBasp's pins on the kit and
about 0.4 V with only C1. We have not tried it. Take the jumper off before you measure.

### Check the supply and the clock

Measure the supply with a multimeter set to DC volts: our oscilloscope, at 2 V a division, gave
4.05 V, 3.93 V, 3.93 V and 3.99 V for T.VCC in four readings in a row, too far apart for these
margins. With the adapter at 5 V and the firmware running, put the black lead on GND and the red one
on the T.+3.3V test point, which is the same point as JP4 pin 2, then on T.VCC. Keep the tip off JP4
itself: the pin next to pin 2 is GND, and a tip that touches both shorts the 5 V. Then put both
leads across the shunt, on JP2's pins 1 and 2. T.VCC must read 3.8 V or more and no more than 0.5 V
below JP4 pin 2, and the shunt under 0.3 V. If one of them is off, unplug the adapter, fit a smaller
shunt ("Plug-in shunts"), plug the adapter back in and read again. Going below 4.7 Ω raises T.VCC by
0.04 V at most on our fourth board: R5 and the contacts still take 0.44 V ("What changes"). If that
is not enough, go back to 3.3 V and 8 MHz. The chip's reset at low voltage acts only below 2.5 V to
2.9 V ("The shunt's size"), so it does not stop a chip that gets less than 3.8 V. The multimeter
shows the average: each jump of the chip's current pulls T.VCC lower for a moment, so keep it a
little above 3.8 V. By our reckoning those moments would also take T.VCC more than 0.5 V below JP4
pin 2 with the 4.7 Ω ("What changes"), and the multimeter cannot show them.

Our serial adapter sits in a USB hub with a power supply of its own. With the 10 Ω shunt, JP4 pin 2
read 5.2 V and T.VCC 4.68 V, 0.52 V below it (we read T.VCC on JP2 pin 2, the same point). The shunt
read 81.9 mV, so the chip's VCC pin took 8.2 mA at 16 MHz. The 22 Ω shunt left T.VCC at 4.6 V, 0.6 V
below JP4 pin 2, with 171.5 mV across it, and the pickup, whose own shunt is 10 Ω, at 4.43 V against
5.02 V, 0.59 V below. That is 0.09 V more than with the plug-in 10 Ω shunt at the same 5.02 V
("Setup problems we met"), and we have not measured where it goes. By our reckoning a 4.7 Ω shunt in
the pickup would still leave T.VCC about 0.56 V below. The 51 Ω shunt went furthest: T.VCC 4.438 V,
0.764 V below JP4 pin 2's 5.202 V, and 371.4 mV across the shunt, past AVCC's 0.3 V too. JP4 pin 4,
where the adapter's TX comes in, then read 5.123 V, 79 mV below JP4 pin 2; with the 10 Ω shunt it
had read 2 mV below. We think current was flowing out of the adapter's TX into the chip's RX pin,
through the diode that protects that pin [8], and on to VCC: TX sat 0.685 V above T.VCC, against
about 0.52 V with the 10 Ω shunt. Our chip still loaded its firmware, answered, and gave up the
password and the key in every run with that shunt, but that is one chip, and the data sheet promises
nothing there. JP4 pin 2 also moves with the hub's own supply ("Setup problems we met"), so read it
before each run.

A build answers at 38400 baud only on the crystal it was made for, so its answers show that build
and crystal match ("Check the chip" says how to see them). optiboot is one build for both clocks,
so the speed that avrdude needs shows the clock: 115200 at 16 MHz, 57600 at 8 MHz. In the SPA, each
right character keeps the chip busy 10 ticks longer ("The password check"): 0.625 µs at 16 MHz
against 1.25 µs at 8 MHz.

![Each right character at 8 MHz and at 16 MHz](docs/img/fast_1_each_character.png)

The coax cable from X1 with the 22 Ω shunt, without `--low-pass`, the same board and firmware
source: at both clocks spa.py took every character at M = 1. Each line is one capture of a right
prefix minus one capture of its reference. Mind the scale bars: 50 mV at 8 MHz, 100 mV at 16 MHz.
The first mark sits at 2.75 µs at 16 MHz, not at half of 3.5 µs, because the 16 MHz build holds its
trigger pulse for 34 ticks, 2.125 µs, close to the 2.25 µs of the 8 MHz build ("The trigger", "The
password check").

### A bigger shunt: more signal, and more noise

Measuring through the coax cable from X1 (`--coax`), we swapped the shunt ("Plug-in shunts"); at
8 MHz we moved nothing else. At 16 MHz the 51 Ω runs came last, after the probe's runs below,
through another cable of the same kind: the first had broken at a connector ("Setup problems we
met"). For every 16 MHz run through the cable, we added `--volts-per-div 0.05`: at `--coax`'s 0.02 V
a division, channel 1 holds 0.2 V, and over their 70 µs the CPA's captures spanned from 0.21 V with
the 10 Ω shunt to 0.27 V with the 51 Ω one (the table looks only at 2.6 µs to 8 µs). The 0.05 V
scale also adds more of the oscilloscope's own noise, 1.1 mV rms in each capture against 0.45 mV, so
compare the noise column only between rows of the same clock. At 8 MHz, at 0.02 V a division, cpa.py
counted 17 to 169 clipped samples in each run with the 51 Ω shunt, and found the key each time. The
signal and noise columns are from 64 captures of the attempt "0" with each shunt, from 2.6 µs to
8 µs, after spa.py's filter, with the captures lined up with their average. Each SPA cell gives the
first sigma of each position line, the leader's, from the lowest to the highest in two runs, and
every run found the password at M = 1 but the two at 8 MHz with the 10 Ω shunt and no `--low-pass`.
Each CPA cell gives two runs' medians, over 20 random orders of each run's 1,000 captures, of how
many captures cpa.py needed for the whole key, counted as "How many captures" does:

| | Signal, lowest to highest | Noise in one capture, rms | SPA without `--low-pass`, sigma | SPA with it, sigma | CPA without `--low-pass`, captures | CPA with it, captures |
|---|---|---|---|---|---|---|
| 8 MHz, 3.3 V, 10 Ω | 73 mV | 1.5 mV | M = 2: 425 and 540 captures | 24.4 to 35.7 | 150 and 150 | 150 and 200 |
| 8 MHz, 3.3 V, 22 Ω | 92 mV | 1.8 mV | 9.3 to 16.4 | 21.5 to 34.9 | 150 and 150 | 150 and 150 |
| 8 MHz, 3.3 V, 51 Ω | 112 mV | 2.2 mV | 13.5 to 29.2 | 18.2 to 32.2 | 150 and 150 | 150 and 150 |
| 16 MHz, 5 V, 10 Ω | 130 mV | 3.2 mV | 11.0 to 18.3 | 14.5 to 23.0 | 100 and 100 | 150 and 150 |
| 16 MHz, 5 V, 22 Ω | 155 mV | 4.3 mV | 15.2 to 24.4 | 13.2 to 20.9 | 100 and 100 | 150 and 150 |
| 16 MHz, 5 V, 51 Ω | 204 mV | 4.9 mV | 15.1 to 25.6 | 14.4 to 21.5 | 175 and 150 | 150 and 150 |

With shunts 2.2 and 5.1 times bigger, 22 Ω and 51 Ω against 10 Ω, the signal grew only 1.2 to 1.3
times and 1.5 to 1.6 times, at both clocks. The noise in the table grew about as much, so the signal
over noise changed little at each clock: about 50 at 8 MHz, 36 to 42 at 16 MHz.

The chip itself holds charge, like a capacitor between its VCC and GND pins: on a bare ATmega328P,
out of its board, two multimeters read 1.5 nF and 1.77 nF between pins 7 and 8. "The board" says why
no capacitor goes between R1 and the chip; this one is inside the chip, where nobody can leave it
out. Each change of the chip's current splits between the shunt and that capacitor, as in
"Impedance: the pickup on the shunt", and a capacitor holds back slow changes more than fast ones.
So the slow changes go mostly through the shunt, and a bigger shunt makes them bigger. The fast ones
come mostly from the chip's own charge, and a bigger shunt hardly makes them bigger, since little of
their current goes through it. Slow here means 0.5 MHz to a few MHz: slower than the ticks, faster
than what spa.py's filter takes out.

![How much more signal the 51 Ω shunt gave than the 10 Ω one](docs/img/fast_2_shunt_size.png)

The line shows that model: each shunt with a capacitor beside it, of the size that matches our
captures best, 2.2 nF at both clocks. That is more than the multimeters read on a bare chip, and we
have not measured where the rest comes from: the cable and the oscilloscope's input hang on T.VCC
too, through the 100 nF capacitor, and a running chip may act as a bigger capacitor than one with no
power. The points start with the band from 1 MHz to 2 MHz, where the fit starts.

Split by frequency, before the captures are lined up, only the noise below 20 MHz grew with the
shunt. From 0.5 MHz to 20 MHz one capture carried 1.00, 1.49 and 2.01 mV rms at 8 MHz with the 10,
22 and 51 Ω shunts, and 2.79, 4.05 and 4.77 mV at 16 MHz; above 20 MHz it carried 1.44 mV to 1.53 mV
at 8 MHz, most of it in the FM band, and 2.12 mV to 2.42 mV at 16 MHz. We think the noise below
20 MHz comes through the shunt with the chip's current, as the signal does; above it, at 8 MHz, it
is the oscilloscope's own and the radio's, which a bigger shunt does not make bigger. spa.py adds up
the difference over 8 µs, every frequency from 0.5 MHz up included, and the oscilloscope's 20 MHz
limit only weakens what is above it, so a bigger signal stands higher above that fixed part of the
noise. At 8 MHz without `--low-pass`, spa.py took every character at M = 1 with the 22 Ω and 51 Ω
shunts, and with the 10 Ω one both runs climbed to M = 2: there its best candidates at M = 1 stood
4.7 to 6.6 sigma above the others, close to the 5 that spa.py asks for ("A score for each
candidate"). In "The setups side by side", on the same board, the cable with the 10 Ω shunt gave 9.0
to 13.5 sigma at M = 1 in both of its runs without `--low-pass`. Those runs had the LED off in C3's
receptacle and the Bus Pirate 6 plugged in; these had the LED out of its receptacle and the Bus
Pirate 6 unplugged. The difference is the FM band: one capture of these runs carried 1.0 mV to
1.3 mV rms of it, against 0.8 mV to 0.9 mV in those. With that band taken out of the averages that
spa.py saved, the two gave about the same at M = 1, 30 to 49 sigma and 33 to 57. We have not found
why more radio came in. `--low-pass` takes away almost all of the noise above 20 MHz ("The filter"):
with it every shunt gave M = 1 at 8 MHz, and the 10 Ω one did at least as well as the 51 Ω one, at
24.4 to 35.7 sigma against 18.2 to 32.2. At 16 MHz every run through the cable found the password at
M = 1, with the option or without it.

Every CPA run found the key with its 1,000 captures. The bigger shunt did not raise the right
guesses' correlation: over the 16 bytes, the median of the right guess's largest |r| was 0.59 to
0.61 with the 51 Ω shunt against 0.63 to 0.64 with the 10 Ω one at 8 MHz, and 0.72 to 0.73 against
0.77 at 16 MHz, in the runs without `--low-pass`. It did not lower the captures the CPA needed
either: at 8 MHz the median was 150 with every shunt, and at 16 MHz 100 with the 10 Ω and 22 Ω
shunts against 175 and 150 with the 51 Ω one. With `--low-pass` the medians were 150 to 200 at 8 MHz
and 150 at 16 MHz with every shunt, so at 16 MHz the option slowed the CPA through the cable with
the 10 Ω and 22 Ω shunts.

### The 10X probe at 16 MHz

At 16 MHz, spa.py through the 10X probe with its long ground clip needed far more captures than
through the coax cable. On our fourth board we put the probe on JP2 pin 2, the same point as T.VCC,
with its clip on the GND point by the RST button, and ran spa.py with `--probe` four times as above,
with the 22 Ω shunt and then with the 10 Ω one:

| Shunt | spa.py without `--low-pass` | With it |
|---|---|---|
| 22 Ω | 1,195 captures in 173 s, M up to 4; 2,427 in 347 s, M up to 8 | 579 in 85 s, M up to 2; 768 in 112 s, M up to 4 |
| 10 Ω | 4,891 captures in 704 s and in 700 s, M up to 16 | 961 in 140 s and 1,197 in 173 s, M up to 4 |

Through the cable, with the same shunts, every run took 271 captures, spa.py's floor, so the probe
needed at least 2 to 18 times as many. `--low-pass` divided the probe's captures by 1.6 to 4.2 with
the 22 Ω shunt and by 4.1 to 5.1 with the 10 Ω one, though at 16 MHz the low-pass filter keeps only
2 % of what repeats once a tick. We think spa.py still sees the check in how the chip's current
changes over many ticks, which is slower than the ticks. Before the 10 Ω runs, the serial adapter's
hub had lost its own supply, perhaps during the 22 Ω runs ("Setup problems we met"); without it the
10 Ω runs took about as many captures, 4,423 and 3,955 without the option and 1,045 and 1,201 with
it, and we ran them again once the supply was back. cpa.py found the key in every run through the
probe. With the 22 Ω shunt it needed medians of 450 and 350 captures without `--low-pass` and 150
and 200 with it, and with the 10 Ω one 550 and 350 without it and 200 and 200 with it. Through the
cable it needed 100 without the option and 150 with it.

The probe's ground lead, the wire from the probe to its ground clip, lets the FM radio in. In the 64
captures we took before the runs with each shunt, the noise in the FM band, 80 MHz to 110 MHz, came
to 8.4 mV and 9.2 mV rms through the probe, against 1.4 mV and 1.5 mV through the cable. The 16 MHz
line, the part of the signal at the clock's frequency, a smooth wave that rises and falls once each
tick, came to 0.86 and 0.90 of the cable's. On our third board, while it still had receptacles at R1
and the 51 Ω shunt in them, we put a 10X probe on T.VCC, on channel 2, next to the coax cable on
channel 1. That board too ran past the 0.5 V rule with that shunt: T.VCC read 4.39 V, and JP4 pin 2
about 5 V. We compared the probe's captures with the cable's, with the probe's ground joined in five
ways, one run each:

| The probe's ground | Its 16 MHz line, as a fraction of the cable's |
|---|---|
| The long clip on the GND point by the RST button | 0.39 |
| The long clip on the GND point by X1, its lead hanging | 0.39 |
| The same clip and point, its lead wound around the probe and taped | 0.89 |
| The long clip on a GND pin of JP2 | 0.89 |
| The ground spring on a GND pin of JP2 | 0.87 |

![Two runs of a 10X probe next to the coax cable at 16 MHz](docs/img/fast_3_ground_lead.png)

In two of the five runs the probe lost more than half of the 16 MHz line. We think its hook held
T.VCC's metal badly in those two ("The probes" says how to check it), and that the lead did not do
it. That same night, on the same board with the 22 Ω shunt, another 10X probe with its long clip by
the RST button kept 0.95, 0.68 and 0.50 of the line in three runs, its hook put on again before the
second and before the third. The tip, the lead and the board also make a loop, a coil of one turn,
and the chip's changing current can make a voltage in it ("The transformer"). That voltage would
grow with the frequency ("The coil"), but from 10 MHz to 40 MHz the hanging lead gave about the same
part of what the wound one gave, between 0.4 and 0.5 of it. We did not put the hook on again with
the lead hanging, so this is not proved. If your probe loses the fast part of the signal, check its
hook first. The ground spring let in the least radio, 1.0 mV rms in the FM band, against 2.6 mV to
5.2 mV in the four runs with the long clip. With the jumper on JP2's pins 2 and 4, pins 3 and 4
carry T.VCC next to the GND pins 5 and 6, so a clip there must touch nothing but its own pin. We did
not repeat these five runs at 8 MHz.

![The ground lead wound around the probe](docs/img/lead_taped.jpg)

Our wound lead: around the probe's body and taped to it, its clip on the GND point by X1 at the
bottom; its probe has its tip on T.VCC.

### The pickup with no amplifier

Our pickup works with no amplifier at both clocks, the LED taken out: the transformer's SMA straight
to channel 1 by a coax cable, through the 50 Ω terminator, at 0.02 V a division. At 3.3 V the pickup
keeps T.VCC inside the 0.5 V rule of "What changes"; at 5 V ours, on its own 10 Ω, went past that
rule, and by our reckoning a 4.7 Ω shunt in it would too ("Check the supply and the clock"). So on
the Notduino use a pickup like ours only at 3.3 V and 8 MHz. The transformer passes no steady
voltage, so the terminator is safe here, unlike on X1 with a jumper on JP2. From the `rfsnitch`
folder, with the password firmware on the chip for spa.py and the AES firmware for cpa.py:

```
venv\Scripts\python spa.py --port COM5 --volts-per-div 0.02
venv\Scripts\python cpa.py --port COM5 --volts-per-div 0.02
```

Every SPA run found the password at M = 1: at 26.9 to 43.4 sigma at 8 MHz and 14.7 to 25.0 at 16 MHz
without `--low-pass`, and 26.1 to 44.6 and 16.3 to 28.3 with it. Without `--low-pass`, the CPA
needed medians of 150 and 150 captures at 8 MHz and 100 and 100 at 16 MHz; with it, 175 and 150 at
8 MHz and 150 and 150 at 16 MHz.

At 16 MHz the pickup's signal took the amplifier to the limit of its output ("The amplifier and the
50 Ω load"). At 0.5 V a division, where channel 1 holds -2.5 V to +2.48 V, the first `auto offset`
line through the amplifier read -0.900 V to +0.900 V, the larger peaks 1.0 times the others; through
the pickup alone, at 0.02 V a division, it read 2.2 times, its larger peaks pointing up. With the
10 dB attenuator between the transformer's SMA and the amplifier, the line read -0.360 V to
+0.760 V, 2.2 times again. From lowest to highest, our 64 captures of "0" spanned a median of 77 mV
through the pickup alone, 1,088 mV (14 times that) with the attenuator and the amplifier, and
1,752 mV (23 times) through the amplifier alone. Our amplifier gave 31 to 32 times on its own from
5 MHz to 10 MHz ("The amplifier and the 50 Ω load"), so without the attenuator it was at its limit.
At 8 MHz the same three spanned medians of 59 mV, 708 mV (12 times that) and 1,400 mV (24 times):
there too the amplifier was at its limit. Screw the attenuator on with all the USB cables unplugged,
the amplifier's too ("Wire it").

At 0.2 V a division, the default of spa.py and cpa.py, the captures through the amplifier alone
filled 86 % to 90 % of the window at 16 MHz, and both programs said so. cpa.py's captures of the
encryption reached -0.96 V, and in each of its four runs of 1,000 captures it counted 20 to 28
clipped samples; spa.py counted 1 in one of its four runs. Each run still found the password or the
key. `--volts-per-div 0.5` gives the window more room, but only the attenuator keeps the amplifier
inside its range. With the attenuator we ran at 0.2 V a division at 16 MHz and at 0.1 V at 8 MHz,
the steps at which our 64 captures of "0" stopped reaching the window's ends; at 8 MHz cpa.py still
counted 330 to 402 clipped samples in each run, and found the key each time.

![The pickup, the 10 dB attenuator and the amplifier](docs/img/pickup_pad_lna.jpg)

The attenuator is the silver part, the gold ones between it and the transformer's SMA connector are
SMA adapters, and the amplifier sits on top. The photo is from our third board, of which only a
corner shows at the left edge. The pickup lies beside the board here, out of its receptacle. If
yours plugs in too, put it in, as "Our pickup" says, before you power the board.

### Both clocks side by side

The same board and bench, the LED taken out, all without `--low-pass`, the cells as in the table of
"A bigger shunt: more signal, and more noise"; every SPA run was at M = 1 but the cable's with the
10 Ω shunt at 8 MHz. The pickup alone ran at 0.02 V a division, the amplifier alone at 0.2 V, and
the attenuator and the amplifier at 0.1 V at 8 MHz and 0.2 V at 16 MHz:

| | 8 MHz, 3.3 V: SPA, sigma | 8 MHz: CPA, captures | 16 MHz, 5 V: SPA, sigma | 16 MHz: CPA, captures |
|---|---|---|---|---|
| Pickup, no amplifier | 26.9 to 43.4 | 150 and 150 | 14.7 to 25.0 | 100 and 100 |
| Pickup, attenuator and amplifier | 22.7 to 33.7 | 150 and 150 | 14.7 to 27.2 | 100 and 100 |
| Pickup and amplifier, no attenuator | 20.3 to 36.3 | 175 and 175 | 16.1 to 24.2 | 100 and 100 |
| Coax cable from X1, 10 Ω | M = 2: 425 and 540 captures | 150 and 150 | 11.0 to 18.3 | 100 and 100 |
| Coax cable from X1, 51 Ω | 13.5 to 29.2 | 150 and 150 | 15.1 to 25.6 | 175 and 150 |

At 16 MHz the CPA needed fewer captures in four of the five rows, a median of 100 against 150 to
175 at 8 MHz; with the 51 Ω shunt it needed 175 and 150 against 150 and 150. cpa.py
records 70 µs at both clocks, from 5 µs before the trigger to 65 µs after it, and at 16 MHz the chip
gets twice as far into the encryption in that time. In every 16 MHz run of the table, three to five
key bytes, 1, 2 and 6 among them, leaked most 34.2 µs to 40.3 µs after the trigger, where the cycle
simulator puts MixColumns: at 8 MHz that work comes after the capture ends. In every 8 MHz run, the
latest of the 16 bytes' peaks came 64.6 µs to 64.7 µs after the trigger, just before the capture
ends. We cut the saved 16 MHz captures to the part of the encryption that an 8 MHz capture holds:
the CPA then needed 100 to 200 captures in the five rows, against 150 to 175 at 8 MHz. The medians
of the cut captures were 150 and 150 with the pickup alone and with the attenuator, 200 and 200 with
the amplifier alone and with the 51 Ω shunt, and 100 and 150 with the 10 Ω one. So the 16 MHz runs
needed fewer captures because their 70 µs hold twice as much of the encryption.

In the SPA the pickup did at least as well as the cable with the 10 Ω shunt: 26.9 to 43.4 sigma at
8 MHz, where the cable needed M = 2, and 14.7 to 25.0 at 16 MHz against 11.0 to 18.3. With
`--low-pass`, which takes out almost all of the FM radio, the cable too needed only M = 1 at 8 MHz,
at 24.4 to 35.7 sigma against the pickup's 26.1 to 44.6. Without the option, the pickup alone at
0.02 V a division gave the SPA higher sigmas than with the amplifier at 8 MHz, 26.9 to 43.4 against
20.3 to 36.3 and 22.7 to 33.7, and about the same at 16 MHz. In the CPA the pickup alone and the
cable with the 10 Ω shunt needed the same medians, 150 at 8 MHz and 100 at 16 MHz. The amplifier
alone needed 175 at 8 MHz, against 150 for the pickup alone and with the attenuator, and all three
needed 100 at 16 MHz. With the LED blinking we ran the pickup at 8 MHz only, in "The setups side by
side".

## A differential probe: NewAE's CW501

You do not need this part for the attacks. It answers one question: how does our pickup compare with
a probe made to read shunts like ours? NewAE's CW501 is such a probe [33], [39].

The CW501 is a differential probe: it has two tips and sends the oscilloscope the difference between
them, so it can sit on the shunt with no ground clip ("A differential probe, and the pickup"). Its
tips are two female pins that plug onto JP2's pins 1 and 2, the two ends of R1. From about 20 kHz up
it makes the voltage between them ten times bigger [33], [39].

We compared it at 3.3 V and 8 MHz, with the LED of "Noise on purpose: the LED" off and blinking:

- With our pickup, on our fourth board, the two did about equally well. Each spa.py run took 271
  captures, the fewest it takes, through either of them. For the key the CW501 needed 100 to 150
  captures, and the pickup with no amplifier 150 to 200 ("Next to the pickup, on the fourth board").
- With the 10X probe, on our second board, the two came close with the LED off and the low-pass
  filter of "The filter": 200 captures for the key through the CW501, and 250 through the probe.
  With the LED blinking the CW501 needed 250, and the probe 450 ("The attacks on the second board").

The CW501 also shows what a blinking LED does to the current in R1, and why no probe across R1 can
take that out ("The LED's mountains through the CW501").

To use one you need the CW501, its CW503 supply with the flat cable that joins them, a 50 Ω coax
cable from SMA to BNC and a small screwdriver. **Power the CW503 before the board, and turn the
board off before the CW503. In any other order, the board's 3.3 V may damage the CW501 for good**:
read "The CW501 and its supply" first.

### The CW501 and its supply

![NewAE's CW501 and its CW503 supply](docs/img/diff_cw501_supply.jpg)

The small blue board is the CW501, here not yet on a target, and the red box is its supply, NewAE's
CW503. A flat cable with six wires joins them, in any of the CW503's 6-pin sockets, which share one
pinout [40]. The CW503 gives the CW501 +7.8 V and -7.8 V, and takes its own power from a micro-USB
cable or from the 5 V adapter that comes with it. Its three Power Good LEDs, for its +7.8 V, -7.8 V
and +3.3 V outputs, stay lit while those outputs are up [40]. The CW501's amplifier, an AD8129 [39],
[41], needs its supply at least 2 V above and below the voltage on the shunt [33], and +7.8 V and
-7.8 V leave plenty of room around our 3.3 V. Off the board, the CW501's red PWR LED and one of its
two green LEDs are lit; "Set its null" below puts the green one out. The silver part on its SMA
connector is an SMA saver: an adapter that stays on the connector, so that it wears out instead of
the CW501's own connector as cables go on and off.

**Power the CW503 before the board, and turn the board off before the CW503.** The AD8129 allows any
input from 0.3 V below its negative supply to 0.3 V above its positive one, and past those limits
its data sheet warns of permanent damage [41]. With the CW503 off, the CW501's supplies are not
powered and sit near 0 V, and the 3.3 V on JP2 is far outside that. So plug the CW503 in first and
wait for its Power Good LEDs, then plug the serial adapter into the PC, which powers the board. To
stop, unplug the serial adapter first, then the CW503. On a kit built as NewAE ships it, C6 and C7
still hold some voltage once the adapter is out: before you unplug the CW503, and before you plug
the CW501 onto JP2, wait until T.VCC reads under 0.3 V on the multimeter. Take the CW501 off JP2
before you run the board without the CW503.

The CW501's output leaves through a 49.9 Ω resistor to its SMA connector (R5 on the CW501's
schematic [39], not the board's R5). Into the oscilloscope's 1 MΩ, above about 20 kHz, the CW501
gives its full ten times. What bounces back up the coax from that 1 MΩ ("The amplifier and the 50 Ω
load") ends in the 49.9 Ω, which matches the coax. A 50 Ω terminator would share the voltage with
that 49.9 Ω, half each, and the oscilloscope would get only half: take the CW501's coax to channel 1
with no terminator. Channel 1 stays at 1X: the CW501 makes the shunt's voltage ten times bigger,
where a 10X probe makes it ten times smaller, and spa.py and cpa.py set channel 1 to 1X themselves.
Once the coax is on, the metal of the SMA connector and of the SMA saver is the oscilloscope's
ground ("Every ground clip is the same wire"): keep them off the board, as with the pickup's SMA
connector ("Our pickup").

On JP2's pins 1 and 2 a jumper would short R1 ("Build the board"); the CW501 does not, since its
amplifier's inputs draw only a few µA as long as the voltage across R1 stays under about 0.5 V [41].
The CW501 has a common-mode reference point, a hole marked GND where a wire can join its ground to
the board's [33]; the CW503's converters keep the probe's ground apart from its own USB [40]. We
left that hole empty: on our bench the coax ties the CW501's ground to the oscilloscope's, and the
trigger probe's ground clip ties the board's GND to the oscilloscope's too.

The CW501's inputs also put a little capacitance on the circuit. To get an idea of how much, we made
a quick measurement with what we had on the bench. A signal generator fed one input through a 10 kΩ
resistor, with the other input and the generator's ground on the CW501's ground, and the CW503 on.
The resistor and the input's capacitance form a low-pass filter. We read the CW501's output with the
resistor in place and again with it shorted. The ratio of the two showed how the voltage at its
input fell as the frequency rose from 0.5 MHz to 8 MHz, and that gave about 3 pF, for the CW501 as
it comes, with its two female input pins. It was rough work, so take the 3 pF only as an
approximate figure. For comparison, Siglent's data sheet gives our 10X probe, a PP215, 13 pF to
17 pF, and an older edition gives 16 pF to 20 pF [20].

![The CW501 on JP2 of the second board, drawn](docs/img/setup_diff.png)

### Set it up

1. If the CW502 is on X1, take it off first, as "NewAE's CW502 amplifier" says. Unplug the serial
   adapter and the CW503. Take every jumper off JP2, and any wire or hook off its pins 1 and 2. If
   your pickup is on the board, take it off. With an amplifier, first unplug the amplifier's USB-C
   cable from the hub ("Wire it"). Then take the coax cable and the 50 Ω terminator off channel 1,
   and the amplifier off the pickup. If you soldered the pickup's two wires to R1, take the trigger
   probe off the board. With your safety glasses on, desolder the wires, then put the probe back. On
   our fourth board we took the pickup out and put the plug-in 10 Ω shunt of "Plug-in shunts" in
   R1's place.
2. On a kit built as NewAE ships it, wait until T.VCC reads under 0.3 V ("The CW501 and its
   supply"). Then plug the CW501 onto JP2's pins 1 and 2, the row next to R1 (the photo of JP2's
   rows is in "Noise on purpose: the LED"). We put its + input on pin 2, on T.VCC's side; the other
   way round only turns the trace over.
3. If the 10X probe is on channel 1, move its plug to channel 2 or take it off. Run a 50 Ω coax
   cable, SMA to BNC, from the CW501's SMA connector to channel 1, with no terminator, and the flat
   cable from the CW501 to the CW503.
4. Leave the trigger probe as in the lessons: its tip on T.TRIG, its ground clip on GND, its plug in
   EXT.
5. Plug in the CW503. Wait for its Power Good LEDs and for the CW501's red PWR LED, which gets its
   power through the flat cable. If the red one stays dark, unplug the CW503, push both ends of the
   flat cable in and start this step again. With the Power Good LEDs and the red one lit, plug in
   the serial adapter.
6. Set the null, as the next part says.

The 10X probe of the drawing, on T.VCC and channel 2, is there only to compare: the attacks through
the CW501 need only its coax on channel 1 and the trigger probe.

### Set its null

The chip takes a steady current, so there is always a steady voltage across R1. The CW501 cancels it
with a trimmer, a small adjustable resistor turned with a screwdriver, so that its output rests
halfway between its supplies and does not stick at the end of its range [33]. Setting the null means
turning that trimmer. Two green LEDs beside it show which way to turn it, and with both out the null
is set [33]:

1. Set it with everything as it will be when you measure and with the board running its firmware:
   NewAE asks for the target powered and clocked [33]. On our bench a 50 Ω terminator was still on
   channel 1 the first time, and taking it off lit a green LED again; the photos below are of that
   first null.
2. Turn the trimmer's screw until the lit green LED goes out; NewAE's page shows which way in a
   photo [33]. The trimmer is a multi-turn one [33], so it can take several turns before anything
   changes. If the other green LED lights up, you went past it: turn back a little. Touch only the
   screw with the screwdriver.
3. Before each run, with the chip waiting for the PC, check that both green LEDs are out, and set
   the null again if one is lit. One that blinks while the chip encrypts did no harm in our runs:
   one blinked faintly during the first CPA run of "The attacks on the second board", which found
   the key, and the runs through the CW501 after it, with the same null, found the key and the
   password.

<p align="center">
  <img src="docs/img/diff_null_green.jpg" height="340" alt="The CW501 on JP2 with a green LED lit">
  <img src="docs/img/diff_null_trim.jpg" height="340" alt="Turning the trimmer">
  <img src="docs/img/diff_null_done.jpg" height="340" alt="Both green LEDs out">
</p>

The CW501 standing on JP2 of our second board, behind JP8 and JP9, whose free pins and one label
show in front of it: a green LED lit, then its trimmer turned with a small screwdriver, then both
green LEDs out, with the red PWR LED still on. Its SMA connector, with the SMA saver, points up, and
its flat cable runs down to the CW503.

NewAE expects the CW501's output at about 0 V after the null [33]. Ours averaged +0.03 V on the
second board, with the chip waiting. spa.py and cpa.py center the trace themselves. Their first try
can still reach the edge of the window: through the CW501 with the LED off, cpa.py's first
`auto offset` line ended with `8 samples at the lowest code`, and it moved the offset and tried
again. This is spa.py through the CW501 on the second board, with the LED off:

```
scope: Siglent Technologies SDS1202X-E over USB (USB0::62701::60986::<serial number>::0::INSTR)
auto offset, probe at +0 V: -0.984 to +0.280 V (-0.792 to +0.264 V at 0.05 and 99.95 %), the larger peaks negative, 3.0 times the others
auto offset: +0.24 V, the window -1.240 to +0.752 V
position 0: 'd' at 25.3 sigma and 24.6 on new captures, M = 1, 6 s
position 1: 'r' at 37.3 sigma and 38.0 on new captures, M = 1, 6 s
position 2: '3' at 45.5 sigma and 45.1 on new captures, M = 1, 6 s
position 3: 'g' at 41.5 sigma and 39.9 on new captures, M = 1, 6 s
position 4: 'c' at 46.8 sigma and 46.9 on new captures, M = 1, 6 s
position 5: 'l' at 36.8 sigma and 37.6 on new captures, M = 1, 6 s
position 6: '4', and the target answered OK, M = 1, 5 s
password: dr3gcl4
271 captures in 40 s
alignment: the captures moved up to 2.17 ns, with a standard deviation of 0.59 ns
```

If it does not work through the CW501, check that channel 1 has no terminator, that the CW503's
Power Good LEDs and the CW501's red PWR LED are lit, that the CW501 sits on JP2's pins 1 and 2, and
that both green LEDs are out with the chip waiting. If the red LED is dark or the CW501 sits on
other pins, unplug the serial adapter at once, then the CW503 when T.VCC reads under 0.3 V. Only
then push the flat cable in or move the CW501, and go on from step 5 of "Set it up". "Setup problems
we met" has more of what went wrong on our bench.

### The LED's mountains through the CW501

On the second board, the CW501 went on JP2 as in the drawing above, and the 10X probe of "The
probes" on T.VCC, on channel 2, so that the oscilloscope showed both at once:

<p align="center">
  <img src="docs/img/diff_bench.jpg" height="300" alt="The bench with the LED off">
  <img src="docs/img/diff_bench_led_on.jpg" height="300" alt="The bench with the LED blinking">
</p>

The bench with the LED off, then blinking. On the screen, T.VCC is the upper trace and the CW501's
output the lower one. The CW501 stands on JP2, its coax goes to channel 1 and its flat cable to the
CW503, out of the picture; the 10X probe on T.VCC goes to channel 2, and the Bus Pirate 6 that
blinks the LED is on the left.

We took the two screenshots below after another null, which left the CW501's output at -0.52 V on
average with the chip waiting. For them, the oscilloscope triggered on T.VCC, on channel 2, as it
fell through 3.06 V with the LED off and through 2.92 V with it blinking; the attacks trigger on
EXT, as in the lessons. Channel 1 was at DC, 1X, 0.2 V a division and an offset of +0.12 V, channel
2 at DC, 10X, 0.1 V a division and an offset of -2.75 V, the time base at 5 µs a division, with the
20 MHz limit on both. The f in the top right corner is the oscilloscope's frequency counter, which
reads the trigger channel [11]; here it does not show the LED's 100 kHz, and we did not use it. With
the LED off, neither trace has mountains. T.VCC is near the top, and the CW501's output is a band,
the chip's own fast work:

![The LED off: no mountains on either channel](docs/img/diff_screen_led_off.png)

T.VCC's trace swells in two places, 40 µs apart, with a ripple at 2.8 MHz. The CW501 does not show
that ripple, so it is not current through R1. In other runs too, the 10X probe picked up bursts of
noise at that frequency, and we do not know where they come from ("The setups side by side").

With the LED blinking at 100 kHz, T.VCC shows the mountains, and the CW501's output has none: its
band steps up and down every 5 µs, with a thin spike every 10 µs, where T.VCC starts to climb.

![The LED blinking: the mountains on channel 2, steps on channel 1](docs/img/diff_screen_led_on.png)

Smoothed over 1 µs, which takes the chip's 8 MHz clock out, T.VCC climbed and fell between 2.81 V
and 2.97 V, and the CW501's output stepped between -0.45 V and -0.33 V:

![The LED blinking: T.VCC's mountains, and the CW501's square wave](docs/img/diff_1_slope.png)

The steps follow the slope of the mountains: how fast T.VCC climbs or falls. Each mountain climbs
for about 5 µs and falls for about 5 µs, so its slope stays above zero while it climbs and below
zero while it falls, close to a square wave, a signal that jumps between two levels. The chip holds
charge, like a capacitor between its VCC and GND pins ("A bigger shunt: more signal, and more
noise"). For T.VCC to climb, that capacitor must fill, and the extra charge comes in through R1, on
top of the current the chip works on. When T.VCC falls, the capacitor gives some of its charge back
to the chip, and less comes in through R1. The current that fills a capacitor is its size times how
fast its voltage climbs, so the faster T.VCC moves, the bigger that difference. Over the capture,
the CW501's output follows T.VCC's slope with a correlation of -0.91. It is negative because the
CW501's + input sits on T.VCC's side, pin 2, so more current into the chip pulls the CW501's output
down; the other way round only turns the trace over, as with the transformer ("The pickup's bench").
The CW501 gives ten times that current times R1's 51 Ω, so how far its output moves for each volt
per microsecond of slope gives the chip's capacitance. A straight line fitted to output against
slope gives 2.5 nF, close to the 2.2 nF that "A bigger shunt: more signal, and more noise" found on
our fourth board. The chip's own current also grows with its supply [8]: counting that in makes the
fit better, and the capacitance stays at 2.5 nF. NewAE's page says the CW501 gives less than ten
times below about 20 kHz [33]; with that modeled, the same capture gives 2.3 nF to 2.4 nF, but the
fit is worse. The extra current really flows through R1, so every probe across R1 sees it: a
differential probe takes out only the common mode, what moves both ends of R1 together ("Across the
shunt with two probes and Math").

### The attacks on the second board

With the AES firmware of "Run the CPA yourself" on the chip, cpa.py reads the CW501 on channel 1
with its defaults; with the password firmware, so does spa.py. Leave out `--probe` and `--coax`:
they are for the 10X probe and for the cable from X1.

```
venv\Scripts\python cpa.py --port COM5
venv\Scripts\python spa.py --port COM5
```

For the 10X probe on channel 2, add `--probe --channel 2`, and `--low-pass`, as "The filter" asks
for with the 10X probe. `--channel` names the channel they read, and they turn the other channel
off:

```
venv\Scripts\python cpa.py --port COM5 --probe --channel 2 --low-pass
venv\Scripts\python spa.py --port COM5 --probe --channel 2 --low-pass
```

We ran them in turn on that bench in 37 minutes, with the LED off and blinking. cpa.py ran with
`--traces 1000 --every 1000` through the CW501 and `--traces 2000 --every 2000` through the 10X
probe, so that it took all those captures and then attacked once. Each CPA cell is the median, over
20 random orders of those captures, of how many captures cpa.py needed for the whole key, counted
as "How many captures" does; the range over the orders is in parentheses. One run of the commands
above stops as soon as the key checks out, so it gives one count, like one of the 20 orders; a new
run brings new noise and can need more ("How many captures"). Our CPA runs left `--low-pass` out;
the rows marked "afterwards" put the same captures through its filter, as "What the probe sees"
does:

| CPA on the second board, R1 51 Ω: median captures for the key | LED off | LED at 100 kHz |
|---|---|---|
| CW501 on JP2, channel 1 | 200 (150 to 500) | 250 (150 to 500) |
| CW501, `--low-pass` afterwards | 200 (150 to 300) | 250 (150 to 500) |
| 10X probe on T.VCC, channel 2 | 1,075 (850 to 1,400) | 1,375 (750 to 1,950) |
| 10X probe, `--low-pass` afterwards | 250 (150 to 500) | 450 (300 to 650) |

With the LED off, the low-pass filter cut the 10X probe's captures to less than a quarter, 250
against 1,075, close to the CW501's 200. With the LED blinking it cut them to about a third, 450
against 1,375, more than the CW501's 250. The SPA, one run each:

| SPA on the second board, R1 51 Ω | LED off | LED at 100 kHz |
|---|---|---|
| CW501 on JP2 | M = 1: 271 captures in 40 s, 25.3 to 46.8 sigma | M = 1: 271 captures in 39 s, 18.7 to 24.5 sigma |
| 10X probe on T.VCC | M rose from 1 to 8: 2,123 captures in 304 s, about 5 minutes | M rose from 1 to 16: 4,907 captures in 700 s, about 12 minutes |
| 10X probe on T.VCC, `--low-pass` | M rose from 1 to 2: 384 captures in 57 s | M = 1: 271 captures in 40 s, 5.9 to 16.0 sigma |

271 captures at M = 1 is the fewest spa.py takes ("Run the SPA yourself"), so in those cells only
the sigmas tell the runs apart: the leader's, the first sigma on each position line, from position
0 to position 5.

About an hour before, on the same board and on channel 1, the 10X probe without `--low-pass` had
needed far fewer captures: the SPA took 271 and 384, and the CPA found the key with 300. Its long
ground clip lay close to its hook then, the smaller loop of "Less noise: a ground spring or a coax
cable", and its captures carried 2.0 mV rms in the FM band, against 8.5 mV right after the runs
above. In between, we had taken the probe off the board, hooked it on again on channel 2 with its
clip set the same way, and put the CW501 on JP2.

Then we took the CW501 off the board, its coax still on channel 1, and left the 10X probe as it
was, the LED off. The FM band read 6.3 mV. Without `--low-pass` the SPA took 805 captures, against
2,123 with the CW501 on JP2, and the CPA's median was 550 (450 to 750), against 1,075. With
`--low-pass` the counts did not fall: the SPA took 542 captures, against 384, and the CPA's median,
with that filter put on afterwards, was 300 (200 to 400), against 250. One run each, and the runs
without the CW501 all came after those with it, so a slow change on the bench, such as in the radio,
would look like an effect of the CW501: we cannot say how much of the difference the CW501 made. A
long ground lead picks up radio, and how much it picks up changes with how it lies and from hour to
hour. The CW501 has no ground lead: on our fourth board, with the LED off, its captures carried
less than 2 mV rms in the FM band ("Radio, and power-on").

### Next to the pickup, on the fourth board

On our fourth board we measured the same chip through the CW501, through our pickup alone and with
each of two amplifiers, and in four ways against GND, with the LED off and blinking: "The setups
side by side" has the runs of its two passes. In those runs the CW501 on the plug-in 10 Ω shunt and
the pickup on its own 10 Ω found the password in 271 captures each time, the fewest spa.py takes,
and cpa.py found the key with its 1,000 captures each time. Without `--low-pass`, spa.py's sigmas
through the CW501 were 30.5 to 58.5 with the LED off and 14.6 to 20.8 with it blinking, and through
the pickup with no amplifier 34.5 to 47.2 and 18.1 to 26.5. cpa.py needed 100 to 150 captures
through the CW501 and 150 to 200 through the pickup alone, counted as in "The setups side by side".

### A tone on the supply, from 0.1 MHz to 30 MHz

To see how much of a moving supply reaches the CW501 and the pickup, we fed a tone, a sine
wave of one frequency, from a signal generator, a UNI-T UTG962E, into the supply between R5 and R1
of our fourth board. It went in through the lead below, in C3's receptacle, the LED's place, with
the LED taken out: two 51 Ω resistors in series with a 100 nF C0G capacitor. The capacitor keeps
the board's 3.3 V out of the generator, and the resistors limit the current the generator pushes
in. The generator's ground lead went on the GND test point next to the RST button: like a probe's
ground clip, it goes on GND only. One frequency at a time, with the generator set to 2 V peak to
peak, we measured the tone at T.VCC with the 10X probe on channel 2, its tip on JP2's pin 2, and
across the shunt on channel 1 with the CW501, or the pickup with and without its amplifier, with
no bandwidth limit. We also measured the pickup with NewAE's CW502 in its amplifier's place
("NewAE's CW502 amplifier"). With the CW501 on JP2, turn the generator's output on only while the
CW503 is on: the tone reaches JP2 too.

![Our lead for the generator](docs/img/diff_injector.jpg)

Our lead for the generator: two 51 Ω resistors and a 100 nF C0G capacitor, soldered in a row. In
series, their order does not matter.

![How much of a tone on the supply crosses the shunt](docs/img/diff_2_ripple.png)

The figure divides the tone across the shunt by the tone at T.VCC. Both scales are logarithmic, so
0.1 to 1 takes as much room as 1 to 10, and the model, the dashed line, is straight. The model is
that of "A bigger shunt: more signal, and more noise": the 2.2 nF found there takes a current
through the 10 Ω shunt that grows in step with the frequency f, so the tone across the shunt is 2πf
× 10 Ω × 2.2 nF times the tone at T.VCC, about 0.14 times at 1 MHz. From 0.1 MHz to 2 MHz the
CW501's points stayed between 0.88 and 1.17 times that line, and those of the pickup and its
amplifier between 0.74 and 1.27: the transformer let through about as much of the moving supply as
the differential probe. What both saw comes close to the current that the chip's charge would take,
the same current that makes the LED's square wave above. The pickup's shunt gets less of that
current: with 50 Ω on its output, the pickup takes a sixth ("Impedance: the pickup on the shunt").
The 32 that divides its curve is the amplifier's gain over the pickup straight into 50 Ω, so the
pickup's points should sit at about 0.83 times the CW501's. From 0.5 MHz to 2 MHz, tone by tone,
they came to 0.84 to 0.87 times the CW501's, but to 1.08 times at 0.1 MHz and 0.94 times at 0.2 MHz.
From 5 MHz to 10 MHz both stood below the line, the CW501's points at 0.71 to 0.78 times it and the
pickup's at 0.69 to 0.70: tone by tone, the pickup's came to 0.90 to 0.96 times the CW501's. There
the tone at T.VCC itself came out 1.3 to 1.5 times as strong in the pickup's sweep as in the
CW501's. We think the pickup's red wire did that ("Our pickup"). A wire acts a little like a coil
("The coil"), and the chip like a capacitor. In series, the two make a tone near one frequency come
out bigger on the capacitor, here at T.VCC. By our reckoning 10 cm of wire, with the chip's 2.2 nF,
would give those 1.3 to 1.5 times. We have not tried a shorter wire. If we divide each sweep by its
gain alone and leave T.VCC's tone out, the pickup's tone across the shunt comes to 1.14 to 1.36
times the CW501's from 5 MHz to 10 MHz.

On an earlier day, the same two sweeps on our third board had put the pickup's points at 1.1 to 1.3
times the CW501's from 0.5 MHz to 2 MHz, and at 2.2 to 3.5 times from 5 MHz to 10 MHz. We think the
probe on T.VCC read low in that day's pickup sweep, its hook holding the metal badly ("The probes"):
with T.VCC's tone left out, the pickup's tone across the shunt came to 0.72 to 0.86 times the
CW501's from 0.5 MHz to 2 MHz, against 0.82 to 0.88 on the fourth board. From 5 MHz to 10 MHz it
came to 1.65 to 2.36 times, against 1.14 to 1.36, and we have not found why.

Each curve divides by a fixed gain, 10 for the CW501 and 32 for the pickup and its amplifier ("The
amplifier and the 50 Ω load"), and a gain that changes with the frequency would move its curve up or
down. A sweep through the pickup without the amplifier, at the same frequencies, put the amplifier's
own gain at 31 to 36 times from 0.1 MHz to 10 MHz, which moves its curve there by about a tenth at
most. NewAE's typical response of the CW501 is not flat either: at 30 MHz, the end of the figure, it
is about 2 dB higher than at 2 MHz, and at 90 MHz about 6 dB higher [39]. Below 2 MHz that response
falls, to about 5 dB lower at 0.1 MHz, but the CW501's points in the figure show no such fall. Above
15 MHz the 10X probe that read T.VCC gives less than the coax cable does, 0.86 and 0.90 of it at
16 MHz ("The 10X probe at 16 MHz"), so the right end of the figure is less sure. At 3 MHz the tone
at T.VCC came out weakest, under 1 mV, so the two 3 MHz points are less sure too, and drawn hollow.

### Radio, and power-on

On our fourth board, with the LED off and the 20 MHz limit on, in 64 captures at 0.2 V a division,
the FM band, 80 MHz to 110 MHz, carried 1.9 mV and 1.8 mV rms at the CW501's output, in two sets a
day apart, most of it the oscilloscope's own noise at that scale. Through the pickup, at the
amplifier's output, it carried 9.5 mV and 11.3 mV in two sets six hours apart, its strongest line
near the station at 87.8 MHz ("Less noise: a ground spring or a coax cable"). We did not measure
either gain at those frequencies, so we cannot say how much less radio the CW501 picks up at the
shunt.

An amplifier after the CW501 would get its output at power-on, so we looked at that too, on our
third board, while it still had receptacles at R1. We plugged the serial adapter in three times with
the pickup without its amplifier and three times with the CW501, each into a 50 Ω terminator on
channel 1, the load an amplifier gives, and triggered on T.VCC through the 10X probe; that
terminator was for this test only. At the start of each record, 15 µs before T.VCC crossed 1 V, it
already stood at about 0.5 V to 0.8 V, so these records hold smaller rises than the one in "What the
transformer keeps away from the amplifier". The pickup moved at most 33 mV, in short spikes just
before and during the rise, and averaged over 200 ns it stayed within 1 mV. The CW501's output
started at +0.26 V, spiked up to 88 mV from that level in the same way, and then fell: by the end of
the record, 55 µs after the trigger, its average over 200 ns was 18 mV to 40 mV below that level. We
set its null with the board running, so we think it was heading for the level it has then. We did
not put an amplifier after the CW501: its output is already ten times the voltage across the shunt,
and the attacks above did not need one.

## Setup problems we met

These things went wrong on our benches, and any of them can happen on yours. When a program stops,
first read the last lines that it printed: most of its messages say what to check. Then find what
you see in this table. Many of our problems gave no message at all: an attack took longer, or a
reading did not fit.

| What you see | Where to look |
|---|---|
| avrdude cannot reach the chip through the USBasp | "A new chip", the list of errors after its first run |
| A message ends with `"Install the Python packages" in the README says` | "Install the Python packages": run the venv's Python, `venv\Scripts\python` |
| `no scope found` | "Let Python reach the oscilloscope" |
| `open COM5:` and an error | Close miniterm and any other program that uses the port. If none does, find the port's name as "Load the firmware" says, then see "USB, supplies and the other devices" |
| avrdude says `cannot open port` or `cannot obtain SW version`, or gives up after 10 attempts | "Load the firmware", the text below our run |
| avrdude says `unable to write flash (rc = -1)` | With an LED blinking on the supply, "USB, supplies and the other devices". On a board where the shunt plugs in, "Parts in receptacles" |
| The chip sends nothing in miniterm, or a program says `no b'password'` or `no b'aes'` | "Check the chip" |
| `the target restarted`, or T.VCC under 3.0 V | "The probes". On a board where parts plug in, also "Parts in receptacles" |
| `no trigger in`, or `at the end of the search` | "If spa.py does not find the password", then "Probe points and the trigger probe". `at the end of the search` also comes when the signal is weak: through the pickup or a coax cable, follow the next row too |
| `the traces span only` a few codes, or `a capture is flat` | "The probes": the hook may have lost T.VCC. Through the pickup, "The SPA through the pickup". With a coax cable, "Cables, the terminator and the amplifier" |
| `a larger volts per division` | "If spa.py does not find the password". Through the pickup, "The SPA through the pickup". With a coax cable, "Less noise: a ground spring or a coax cable" |
| M keeps doubling, or cpa.py's key `does not check out` at its last trace | "If spa.py does not find the password" or "If cpa.py does not find the key", then "More captures through the 10X probe". Through the pickup, "The SPA through the pickup" or "The CPA through the pickup" |
| `the scope stopped answering`, or `is the serial adapter still plugged in?` | "USB, supplies and the other devices" |

Our boards go by the numbers of "Experiments with the probe": the first is the board of the lessons,
built as NewAE ships the kit.

### Parts in receptacles

- On a board with receptacles at R1, T.VCC reads low, yet the chip answers and spa.py finds the
  password: look at R1's place. If it is empty, unplug the serial adapter at once, put the shunt in
  and plug the adapter back in. Our third board, while it still had receptacles at R1, once ran with
  nothing in them: the probe read 2.34 V at T.VCC in DC, the chip sent its `password` line and
  spa.py found the password; with the shunt back in, T.VCC read 3.05 V. At 2.34 V the chip is under
  the 2.4 V it needs at 8 MHz [8], and the reset at low voltage that "A new chip" turns on, which
  acts below 2.5 V to 2.9 V, should have stopped it; we did not read that chip's fuses that day. The
  chip must not run that way ("Plug-in shunts"). On our fourth board, with R1's place empty, avrdude
  stopped twice in a row with `Error: programmer is out of sync` and
  `Error: unable to write flash (rc = -1)`, and loaded the firmware once the shunt was back in. On
  both boards we had just done some work and left the shunt out. Look at R1's place before you plug
  the serial adapter in.
- T.VCC reads under 3.0 V, or moves from one check to the next: a part may sit loose in its
  receptacles. On our fourth board, where R1 and R5 sit in receptacles, the probe read T.VCC at
  2.45 V to 2.98 V in six checks while we pushed the plug-in 10 Ω shunt home, tried a second one
  and worked on R5's contact; after one more try it read 3.127 V. Check a plug-in shunt with the
  multimeter as "Plug-in shunts" says, never with a probe across it ("A ground clip on anything but
  GND makes a short circuit"). If the reading wanders, or the current is far from what your other
  shunts give, unplug the serial adapter, push the part home, plug the adapter back in and read
  again.
- The readings do not fit the board you think you have: a part from an earlier test may still sit in
  its receptacles, or in the wrong ones. On our fourth board a 220 µF capacitor stayed at C6 for
  five SPA runs after the test that used it, and another time we plugged it into C7, before R5,
  instead of C6. On that board, with the 10 Ω shunt and the LED blinking, the capacitor at C6
  brought the noise at T.VCC between 0.5 MHz and 20 MHz, after spa.py's filter, down from 2.0 mV to
  0.9 mV rms. Write down what sits in each receptacle, and look again before each run.

### Probe points and the trigger probe

- In DC, the probe's trace falls toward 0 V partway through each capture, and its average reads far
  below T.VCC's 3 V: the tip may sit on TXD, the chip's serial output. That happened three times in
  one morning on our fourth board. Our three checks, 64 captures each in DC while the chip answered
  the attempt "0", averaged 1.17 V to 1.21 V: each capture sat near 3 V until 5.6 µs to 7.2 µs
  after the trigger and then fell toward 0 V, when we think the chip began to send its answer.
  Before the answer, TXD sat near the supply's voltage, so we think a reading taken while the chip
  waits, as in "The probes", would not show it. Look at where the tip sits before each run.
- The probe reads T.VCC lower than the multimeter does, and its reading moves: the probe's hook may
  make a poor contact. On our fourth board the probe read 2.40 V to 2.90 V at the T.VCC test point
  in six checks, between which we also pushed the parts home; at one of them it read 2.82 V while
  the multimeter read 3.026 V there. With the hook on JP2's pin 2, the chip's end of R1 and so the
  same point of the circuit, the probe read 3.024 V, and we measured there from then on. Compare the
  probe's DC reading with the multimeter's ("The probes" says how to take both), and if they differ,
  unplug the serial adapter, hook the probe again or move it to the other point, plug the adapter
  back in and read again. A steady difference of one or two tenths of a volt can be the
  oscilloscope's own.
- spa.py says there is no trigger, or stops with `at the end of the search`: the trigger probe's
  hook, ground clip or BNC may have moved. Each capture is timed from the trigger probe's edge, and
  spa.py slides a capture only 8 samples, 16 ns, each way to line it up ("Lining up the captures").
  A capture that matches best at the end of that search is taken again, up to twice, with `again` at
  the end of the line, and spa.py stops when the third try fails too. A capture that comes a whole
  tick early or late, 125 ns at 8 MHz, can match the wrong tick instead: spa.py then averages it in
  with no message, and needs more captures. On our fourth board the oscilloscope once got no trigger
  at all until we set the trigger probe again. In two other tries we took 64 captures of the attempt
  "0" first: a check of ours put 39 and 61 of them more than 8 samples from the middle one, up to 28
  samples away in the first and about 110 in the second. spa.py, run right after, stopped within
  10 s with `a capture matches the template best -8 samples away, at the end of the search`. One of
  those runs printed
  `alignment: the captures moved up to 12.15 ns, with a standard deviation of 8.40 ns` as it
  stopped; the same command, with the trigger probe set again, printed 2.08 ns and 0.58 ns and found
  the password with 271 captures. Another time, right after we set the trigger probe again, three
  checks of ours found 8, 10 and 15 of 64 captures more than 8 samples away, up to 18: hooking the
  trigger probe again and checking its ground clip, its 1X switch and its BNC did not cure that, but
  tightening everything again did.
- The range in the first `auto offset` line changes from one run to the next: the probe's hook may
  not hold the metal of T.VCC. When ours did not, the range came out narrower, except once, when it
  came out wider, with more noise. On our first board it read -0.072 to +0.044 V with the hook on
  the metal, and -0.048 to +0.040 V with the hook off it. The range alone proves nothing: one
  morning it read -0.052 to +0.032 V with a good contact. Check the hook as "The probes" says.

### More captures through the 10X probe

- Without `--low-pass`, spa.py and cpa.py through the 10X probe need far more captures than in an
  earlier run: the probe's long ground clip picks up FM radio, we think through the loop it makes
  with the tip and the board. How much it picks up changes with how its lead lies ("Less noise: a
  ground spring or a coax cable"). On our second board, the LED off and nothing at C6, with the long
  clip as it first lay on the GND test point next to the RST button, three sets of 64 captures
  carried medians of 6.8 mV to 11.3 mV rms in the FM band, 80 MHz to 110 MHz. Without the option
  spa.py took 2,271 to 4,579 captures and cpa.py 1,500 traces; with it, 540 to 581 captures and 400
  traces. With the clip's lead lying closer to the probe's hook, which makes the loop smaller, the
  band read 2.0 mV and spa.py took 271 to 423 captures either way. With the ground spring it read
  1.0 mV, and all four runs took 271 captures, the fewest spa.py takes. With the smaller loop and
  with the spring, cpa.py needed 300 traces with the option and without it. Each cpa.py count here
  is one run. Keep `--low-pass` in the lessons' commands, and keep the loop small: the clip's lead
  close to the probe's hook, or the ground spring. Even then, bursts of noise that we have not
  traced can make spa.py need more captures through this probe ("The setups side by side").
- Through the 10X probe, spa.py needs more captures with a 10 Ω shunt than with the kit's 51 Ω. At
  3.3 V, with the probe and no amplifier, keep the 51 Ω ("The shunt's size"); at 5 V, for the 0.5 V
  rule, use 4.7 Ω on the Notduino, a shunt we have not tried, with about three quarters of the 10
  Ω's signal by our model ("What changes"). On our fourth board, with the same chip and probe point,
  we ran the lesson's `spa.py --probe --low-pass` with a plug-in 10 Ω shunt in the morning and with
  a plug-in 51 Ω that afternoon, ten times each with the LED off and ten with it blinking at
  100 kHz. With the LED off it took 271 to 1,201 captures with 10 Ω, median 714, and 271 to 579 with
  51 Ω, six of the ten at 271. With the LED blinking it took 846 to 1,386 with 10 Ω, median 1,121,
  and 271 to 579 with 51 Ω, five of the ten at 271.

### Cables, the terminator and the amplifier

- spa.py through the coax cable from X1 climbs to a large M, and an `auto offset` line ends with a
  warning that the traces span only a few codes: check the jumper on JP2's pins 2 and 4 ("Less
  noise: a ground spring or a coax cable"). On our second board we took the jumper off on purpose.
  spa.py warned `the traces span only 3 codes`, printed `at the end of the search` 35 times, each
  followed by `again`, and had found six of the seven characters, two at M = 8 and four at M = 16,
  when we stopped it after 10 minutes. With the jumper on, four runs took 271 captures each, M = 1
  at every position. Put the jumper on with the serial adapter unplugged, never across the row next
  to R1 ("Build the board").
- Through the coax cable from X1, channel 1 shows almost nothing, though the chip answers and the
  trigger fires: if the jumper of the item above is on, suspect the cable first, and change it with
  the serial adapter unplugged. At 16 MHz on our fourth board, which needs no jumper, our 64
  captures of "0" spanned a median of 2 mV from lowest to highest, one step of the oscilloscope's
  codes at 0.05 V a division, twice in a row. The SMA to BNC cable had broken at a connector;
  another one of the same kind gave 238 mV.
- Through the pickup and its amplifier, channel 1 shows almost nothing: check both ends of the
  amplifier's USB-C cable. If the one in the amplifier is loose, unplug all the USB cables before
  you push it in. On our fourth board at 8 MHz, with the 10 dB attenuator between the transformer's
  SMA and the amplifier, we left the amplifier's USB-C out for two tries in a row: in the second, 64
  captures spanned a median of 4 mV at 0.05 V a division, where with the amplifier powered they
  spanned 708 mV at 0.1 V a division. Plug the amplifier's cable into the hub last, once its input
  and output are screwed on ("Wire it").
- Check what sits on channel 1's input each time you change the setup: the pickup takes the 50 Ω
  terminator, with its amplifier ("The amplifier and the 50 Ω load") and without it ("The pickup
  with no amplifier"), and so does the CW502 ("NewAE's CW502 amplifier"); the 10X probe, the coax
  cable from X1 and the CW501 take none ("The probes", "Less noise: a ground spring or a coax
  cable", "The CW501 and its supply"). We once set the CW501's null with the terminator still on
  channel 1, and taking it off lit a green LED again ("Set its null"). With the pickup, unplug all
  the USB cables, and the CW503 too if the CW502 is its amplifier, before the terminator goes on or
  off ("Wire it"). With the CW502 on X1, unplug only the CW503.

### USB, supplies and the other devices

- A run stops halfway with an error after something on the bench moved or lost power: keep your
  hands off the bench while a run goes on, and tape the cables down ("Good habits"). During one run
  of cpa.py, the USB hub with the serial adapter and the Bus Pirate 6 on it lost its connection to
  the PC while one of us was moving the table; we did not prove that the move caused it. cpa.py
  printed `LinkError: read: USBError: [Errno 32] Pipe error`, opened the oscilloscope again, then
  stopped at the next write to the serial port, asking `is the serial adapter still plugged in?`.
  Switching the oscilloscope off and on during a run stopped spa.py with
  `the scope stopped answering`, and unhooking the probes during a run stopped it with
  `a capture is flat in samples 2000 to 3000, where the captures line up`. After anything moves,
  check that every USB device is back and T.VCC reads 3.0 V or more (3.8 V or more at 16 MHz),
  then start the run again.
- A program cannot open the serial port after you changed the setup: the serial adapter may not be
  back on the PC. On our second board, after we unplugged the adapter to put the coax cable on,
  Windows no longer listed its port, and opening the port failed with
  `The system cannot find the file specified.` until we seated its USB plug again. Look for the port
  in Device Manager, as "Load the firmware" says.
- At 5 V, JP4 pin 2, T.VCC and the shunt read lower than before: check the USB hub's own supply. At
  16 MHz and 5 V on our fourth board, the serial adapter's hub ran without its own supply, and
  the multimeter showed it: JP4 pin 2 read 5.02 V where it had read 5.2 V, T.VCC 4.52 V against
  4.68 V, and the 10 Ω shunt 75.1 mV against 82 mV, so the chip drew 8 % less. With the hub's
  supply plugged back in, all three read as before. With and without that supply, spa.py found the
  password and cpa.py the key in all four runs of each. Take the readings of "Check the supply and
  the clock" before each run at 5 V.
- The Bus Pirate 6 gives no answer, or its port does not open: wait and try again. Ours once gave no
  answer to a command while Windows still listed it, and answered the same command a minute later.
  Another time its port failed to open with `A device attached to the system is not functioning.`,
  and opened 2 s later. We have not found why.
- avrdude stops with `Error: unable to write flash (rc = -1)` while the LED blinks: stop the LED
  first, with `g` on the Bus Pirate 6 ("Set the LED blinking"). Only our fourth board needed that:
  on the other three, all 14 loads with the LED blinking at 100 kHz worked. On the fourth, avrdude
  failed two tries in a row on each of two days. Three of those four tries printed the same lines as
  with R1's place empty, above: the chip had restarted in the middle of the load, and we have not
  found why. On both days the same command then loaded the firmware on the first try. On the first
  day we had stopped the LED and changed nothing else. On the second, the Bus Pirate 6 and the
  serial adapter, which powers the board, had both lost their connection to the PC and come back,
  which stopped the LED.

## Prior work, and what rfsnitch adds

A transformer on a chip's supply is not our idea. In his PhD thesis, published in 2005, Sergei
Skorobogatov of the University of Cambridge put a ferrite core transformer in a microcontroller's
power or ground line in place of a resistor. He called it a new approach, and with it an
oscilloscope's standard passive probe gave almost the same result as an active one [42]. Kocher and
his colleagues list a resistor or a current probe in series with a device's power line as ways to
measure its power [9]. The works below are the closest to ours that we know of, each as its own
source describes it. Tell us in an issue what is missing.

### Current probes on the supply

A current probe such as Tektronix's CT-1 is a current transformer: the wire whose current it
measures goes through its core, and it passes only changes, from 25 kHz to 1 GHz [43]. Researchers
measured an FPGA's power with a current probe on its supply wire in 2003 [44], and with a CT-1 in
2009 [45]. An FPGA is a chip whose logic circuits are set by a file loaded into it. A 2021 study
compared the CT-1 with a 2 Ω resistor on an FPGA and on a microcontroller: the CT-1 did better on
the FPGA, and both did well on the microcontroller at the clock speeds tried [46]. Remote CPA labs
for university students started to use a CT-1 in 2020 [47].

Riscure was selling a current probe for side-channel work by 2011 [48]. It goes into a cut in the
supply line: below 200 kHz a 60 mΩ path carries the current, above it a built-in CT-1 picks up the
changes, and a separate 25 dB amplifier follows. Its circuit diagram shows that path as a coil, and
across it a capacitor in series with a transformer's primary [48], as in our pickup. Keysight sells
it today as the DS1201A [49].

The small capacitors next to a chip's supply pins have been used too. In 2009 Abid Uveys Danis and
Berna Örs attacked AES on an FPGA through the current of such capacitors [50], with a current
transformer [51]. In 2012 Colin O'Flynn and Zhizhang Chen wound 7 turns of thin insulated wire
around a capacitor on an FPGA's supply, a coil that picks up the changes in the current through that
capacitor. Through that coil and an amplifier, their CPA on AES took fewer traces than through a
shunt [51].

### A transformer across a shunt

Mathieu Stephan's 2023 board is the closest to ours [52], [53]. A 10 Ω trimmer in the supply line
carries the steady current, and a 10 nF capacitor in series with the primary of a Mini-Circuits
transformer sits across it, as our 100 nF and T1-1T-X65+ sit across our 10 Ω shunt. His transformer
has an impedance ratio of 1:8, so with 50 Ω on its secondary its primary behaves like 6.25 Ω [52].
Two RF amplifiers on the same board, fed by a battery, follow it. He and Roman Korkikian presented
the board at hardwear.io in 2023 [54]. In their CPA on the AES hardware of an ESP32 chip, fewer than
100,000 traces were enough with the board, and with another of theirs that has no transformer; with
a clip-on current probe or a differential probe, 100,000 were too few. They argued that low noise
amplifiers with enough gain let a cheap second-hand oscilloscope do the job [54]. The board's design
files are open, under the MIT license [53], and Stephan sells the board [52]: $25 at that talk [54].

### Cheap power analysis, and teaching it

Colin O'Flynn's "Power Analysis for Cheapskates" (2012) puts a shunt in an ATmega328P's GND or VCC
line, attacks AES on AVR chips with a DPA script in Python, and shows how to build a differential
probe for about $20 [55]. His book with Jasper van Woudenberg has five chapters on power analysis,
among them a bench lab for DPA and one for SPA, which finds an ATmega328P's password one character
at a time with a probe on its shunt, as our SPA lesson does [13]. At 26C3, the 26th Chaos
Communication Congress, in 2009, hunz showed DPA on AES in an AVR with a digital storage
oscilloscope, and his attack used correlation, as our CPA lesson does [56]. The ScaCheapier
workshop at 35C3 in 2018 showed how to break AES with about 5 euro of equipment and a laptop [57].

NewAE's SCA101 course teaches power analysis step by step, in Jupyter notebooks that run with
ChipWhisperer hardware or with power traces recorded beforehand. Two of its labs attack a password
check [2] and AES firmware [3], as our two lessons do.

Our SPA lesson scores each character as the first lab does, by how far its trace goes from that of
an attempt that can never be right. Our CPA lesson counts the place of the right key guess as
ChipWhisperer's analyzer does [4].

### What rfsnitch adds

rfsnitch is a course that starts from scratch, for people new to electronics, built around an RF
transformer pickup you can buy and solder yourself: a T1-1T-X65+ and a capacitor across a shunt,
read on a bench oscilloscope with or without an amplifier module. We measured the pickup on our
boards next to a 10X probe, a coax cable, a capacitor alone and NewAE's CW501, and through NewAE's
CW502 amplifier in place of the module, with our own firmware and Python under the MIT license. We
know of no other public course that teaches SPA and CPA step by step through an RF transformer
across a supply shunt; if you know of one, tell us.

We have not compared our pickup with a CT-1, Riscure's probe or Stephan's board, nor our bench with
NewAE's capture hardware. Our benches join the board's ground to the oscilloscope's ("The
oscilloscope's ground"), so we claim no isolation. Our target is an 8-bit AVR running AES with no
countermeasure against CPA ("How to stop these attacks"), and a password check that stops at the
first wrong character and answers every attempt we send, with no limit or delay. Our firmware raises
a trigger pin for the oscilloscope.

### Our talk at 40C3

We present rfsnitch at 40C3, the 40th Chaos Communication Congress, in Hamburg on 28 December 2026:
"Breaking AES for the Price of a Kebab: DIY Side-Channel Power Analysis Without a ChipWhisperer"
[58]. "Breaking AES" means taking the key out of a chip that runs it: the cipher itself is not
broken. The kebab is what the pickup's parts cost, a transformer and a capacitor; the oscilloscope,
its probes, the amplifier, the target board and the rest of the bench cost extra. Our oscilloscope
alone costs more than the ChipWhisperer-Nano, NewAE's cheapest capture board [21]. "Without a
ChipWhisperer" means without NewAE's capture hardware: our target board is theirs, and so are the
CW501, the CW502 and their CW503 supply ("A differential probe: NewAE's CW501", "NewAE's CW502
amplifier"). ChipWhisperer is a registered trademark of NewAE Technology Inc., and rfsnitch is not
one of their projects. The talk follows this README, the 10X probe first, then the pickup.

## To do: real targets

Cheap boards from the internet make good targets to practice on, and they are closer to what a real
attack meets: they were not built to be measured. Each needs a few changes first. We will
add them here one at a time, with what we changed and what came out. Practice only on boards of your
own, or with the owner's permission.

This part is optional too. We have not run this repository's spa.py and cpa.py on such a board yet.
The soldering is much finer work than the kit's: the chip of the UNO clone below has its pins 0.8 mm
apart.

### The usual changes

- Lift a pin or cut a track, a copper line on the board, so that the chip's VCC pins get their
  supply only through the shunt.
- Put the shunt between the board's supply and the chip's VCC pins, and the pickup across it, as on
  the Notduino ("What the pickup needs").
- Take off any capacitor between the shunt and the chip: it would supply the fast changes in the
  chip's current, and those would not go through the shunt ("The board").
- If the chip then resets or gives wrong answers, unplug the board and solder a C0G capacitor from
  its VCC pins to GND, the smallest that cures it: start at 100 pF, and go up only as far as you
  must. The chip already holds about 1.5 nF to 1.8 nF of its own, and every picofarad you add takes
  a little more of the fast changes away from the shunt ("A bigger shunt: more signal, and more
  noise").
- Bring out the trigger: our firmware pulses PC0, A0 on an Arduino ("The trigger").

### What to have at hand

- A kit of C0G capacitors, from a few pF to a few nF.
- Thin film resistors for shunts, in several values such as 10 Ω, 22 Ω and 51 Ω ("Parts that are
  not ideal" says why thin film).
- Thin enameled copper wire, to join lifted pins and to bridge a cut track. Its coat insulates it:
  take the coat off the ends before you solder them, by scraping, or with the iron if its coat is a
  kind that melts. The smoke of a melting coat can harm your lungs: work where the air moves, and
  keep your face out of the smoke.
- Polyimide tape, also sold as Kapton, to cover the pad under a lifted pin. A pad is the patch of
  copper that a pin is soldered to.
- Copper tape, to make a GND point near the chip: stick it next to a GND pad, touching no other
  metal, since the glue of some copper tapes conducts and would join that metal to GND. Then solder
  it to that pad and check it as "Probes on a board you did not build" checks a GND point.
- Solder, flux, which helps the solder flow, isopropyl alcohol to clean the flux off, a fine
  soldering tip, desoldering braid to take solder off, and a needle or a scalpel blade to lift pins
  and cut tracks.
- A microscope or a strong magnifier: the chip below comes in a TQFP-32, a small square package
  with its 32 pins 0.8 mm apart [8].
- A multimeter with a capacitance range, to check the capacitors you add.
- Alligator clips for the multimeter's leads, so that a lead holds a point on its own.

### Probes on a board you did not build

A board you did not build may have no GND point marked near its chip, and nothing on it tells you
whether its ground is the oscilloscope's. Take these steps only with a low-voltage board like ours,
at 3.3 V or 5 V, powered from a USB port of the PC that the oscilloscope's USB cable goes to,
straight or through a USB hub, as in the lessons: that PC joins the board's GND to the
oscilloscope's ground. With the oscilloscope on the LAN, plug its USB cable into that PC too, and
keep it there while a probe is on the board. Leave a board that runs from a battery or from its own
power adapter for later, and never probe a board fed from the mains, such as one inside anything
that plugs into a wall socket ("Good habits"). On the UNO clone below, the header's GND and A0 are
the points, so only the measurement is left, after the clone's own checks.

With the board's USB cable unplugged:

- Find a GND point near the chip, not on the chip's pins. The chip's data sheet gives its GND pins:
  on the UNO clone's TQFP-32, pins 3, 5 and 21, counted as "An Arduino UNO clone with the ATmega328P
  in TQFP-32" shows [8]. With the multimeter on its ohms range, a test point, a pad or a header pin
  that reads under 1 Ω to one of them, and still does after a few seconds, is GND. If the ground
  clip cannot hold it, solder a short wire to it. Every clip you put on it must touch nothing else,
  no pin of the chip and no other pad [12].
- Give the probe something to hook at each pin you will measure. Never hold a probe's tip, or a
  multimeter's, on a chip's pin while the board runs: the TQFP-32's pins are 0.8 mm apart [8], and a
  tip that slips touches two of them, a short that can damage the board, and a spark there can
  damage the tip [13]. Solder a short piece of the enameled wire, its coat off at both ends, to the
  pin, bend its free end into a small loop for the hook, clear of every other pin and pad, and tape
  the wire down next to the chip so that the probe does not pull on the pin. Or solder it to a test
  point or a pad that reads under 1 Ω to the pin.
- Look at each joint under the magnifier: no solder may join it to the next pin, and if it does,
  take the solder off with desoldering braid and the iron. Then check with the ohms range that each
  wire reads under 1 Ω to its pin, and not close to 0 Ω to GND.

![A probe tip slipping between two pins, and a wire soldered to the pin](docs/img/habit_slip.png)

Then measure, before any probe goes on, as the drawing below shows:

1. Clip the multimeter's black lead, in the socket marked COM, to your GND point. Put its red lead
   in the socket marked V, not in the one for amperes (A), and its dial on volts, on a range of 20 V
   or more if it has ranges. With the oscilloscope's USB cable in the PC, plug the board's USB cable
   into the same PC, with no probe on the board and every probe kept away from it.
2. Touch the red lead to the ring of a free oscilloscope input, or to the metal of a probe's plug in
   one, first in DC volts, then in AC volts: both should read close to 0 V, about what the meter
   shows with its two leads touching each other.
3. If either reads more, with or without a minus sign (a supply point reads about -3.3 V or -5 V),
   your point is not GND, or something keeps the board's GND apart from the oscilloscope's ground,
   and a ground clip there would join two points at different voltages ("The oscilloscope's
   ground"). Unplug the board's USB cable from the PC before you touch the board, and put no probe
   on it until you know why: check the point, and where each USB cable goes.

![Where the multimeter goes before the first probe](docs/img/habit_measure.png)

When both read close to 0 V, unplug the board's USB cable and put the probes on as "Good habits"
says: each ground clip on your GND point first, then each tip.

### An Arduino UNO clone with the ATmega328P in TQFP-32

Many UNO clones carry the ATmega328P in a small square package with 32 pins, a TQFP-32, in place of
the long 28-pin one of the Notduino, and run it at 5 V and 16 MHz, as "At 16 MHz and 5 V, as on an
Arduino UNO" does. Ours came from AliExpress, with a CH340 as its USB-serial chip. If the PC shows
no port for it, install the driver from that chip's maker, as "What to install" says for the serial
adapter.

Read the chip's marking first: it must say MEGA328P, with or without AT before it (the data sheet
lists the ATmega328P-AU and the ATmega328P-AN in TQFP-32 [8]). With another chip, such as an
ATmega328PB, marked MEGA328PB, or an LGT8F328P, stop: its pins may do other things, and nothing here
covers them.

Load the firmware before you change anything, so that a fault found after the change points to the
change. Plug the UNO into the PC, and its bootloader should take the 16 MHz builds over its USB at
115200 ("Load the firmware"). Ours had lost its bootloader, and the USBasp on the UNO's ISP header,
marked ICSP, wrote optiboot back, as "A new chip" says; we left the UNO's USB plugged in. If you do
the same, open the USBasp's Power target jumper first, so that only the UNO's USB feeds the board.
On a USBasp with a jumper for 3.3 V and 5 V in its place, set that one to 5 V and unplug the UNO's
USB until the USBasp is off the board. The ICSP header has plain pins, so the plug fits either way
round ("Build the board"). With the UNO and the USBasp unplugged from the PC, find the row of three
pins that read under 1 Ω to the UNO's pins 12, 13 and RESET: the plug's key, or the mark of its
pin 1, goes on that side. Turned round, the plug puts the UNO's 5 V on the USBasp's RST, a pin that
the USBasp holds at 0 V while it programs. Once the plug is on, plug the UNO back into the PC,
unless the USBasp feeds it. Then plug the USBasp in and write optiboot. When it is done, unplug
both, take the USBasp off the UNO, plug the UNO back in and load the firmware over its USB.

Last, check that the chip answers, as "Check the chip" says, and unplug the UNO.

The pins that matter, from the data sheet's 32-pin TQFP seen from the top, pin 1 at the dot and the
others counted counterclockwise [8]:

| Pin | What it is | What to do with it |
|---|---|---|
| 4 and 6 | VCC | Lift both off the board |
| 3, 5 and 21 | GND | Leave them |
| 18 | AVCC | Leave it on the board's 5 V |
| 23 | PC0, A0 on the board | The trigger |
| 30 and 31 | PD0 (RX) and PD1 (TX) | Leave them: the USB-serial chip talks through them |

Both VCC pins must come off: they feed the same chip, so one left on the board's 5 V would feed it
around the shunt. Work with the UNO unplugged, and keep it unplugged until the checks below pass:
with its VCC pins open, VCC would lose its feed while AVCC and the RX pin still get 5 V, against
the data sheet's rule that no pin but RESET goes above VCC plus 0.5 V [8].

1. Check the count: with the multimeter, pins 4 and 6 read under 1 Ω to the 5 V pin of the board's
   header, and pins 3 and 5 under 1 Ω to a GND pin. Counted the wrong way round, the fourth and
   sixth pins would be 30 and 28.
2. Lift pins 4 and 6 off their pads, one at a time: heat the joint with a fine tip and lift the pin
   just clear of its pad, with a needle or a blade slid under it.
3. Cover the two pads with polyimide tape, so that the lifted pins cannot touch them again.
4. Join pins 4 and 6 with a short piece of enameled wire, arched over pin 5 without touching it:
   pin 5 is GND, and a short there would put the whole 5 V across the shunt.
5. Solder a 10 Ω shunt from that wire to the board's 5 V, at a point away from the chip, such as the
   5 V pin of the header, and the pickup across the shunt. Away from the chip, solder cannot reach
   the lifted pins or the GND pin beside them. The 4.7 Ω of "What changes" is for the Notduino: on
   our fourth board at 5 V, the 10 Ω shunt left T.VCC 0.52 V below JP4 pin 2, 0.44 V of it across R5
   and the contacts. The UNO has no such resistor before VCC: in step 1, pins 4 and 6 read under 1 Ω
   to the 5 V pin. We have not tried 22 Ω on the UNO, and 51 Ω would take AVCC past its 0.3 V limit:
   on our fourth board, at 16 MHz and 5 V, the 51 Ω shunt took 371.4 mV ("Check the supply and the
   clock"). Our shunt and pickup sit on a small board of their own. Stick that board to the UNO with
   hot glue or double-sided foam tape, and let the amplifier and its cables rest on the table, so
   that nothing pulls on the lifted pins.
6. Leave AVCC, pin 18, on the 5 V, and the board's capacitors where they are: they are on the
   supply's side of the shunt now.

Before you plug it in, check with the multimeter, the UNO still unplugged:

- The wire on pins 4 and 6 to the 5 V pin: the shunt's value, and nothing lower.
- Pin 4, then pin 6, to the end of the wire that meets the shunt, a lead's tip on the pin between
  its joint and the chip: under 1 Ω. A joint can look good and still be open if the wire kept its
  coat.
- The wire to GND: not close to 0 Ω. Close to 0 Ω means a bridge, solder that joins two pins, or
  the wire touching pin 5.
- AVCC, pin 18, to the 5 V pin: under 1 Ω.
- The shell of the transformer's SMA connector to each end of the shunt: not close to 0 Ω. The
  shell becomes the oscilloscope's ground, so a reading near 0 Ω is a short circuit ("Our pickup").
- Pins 3 to 7, under the magnifier: no bridge between neighbors.

Then plug it in. With the firmware running, measure in DC at the end of the wire that meets the
shunt, away from the chip: to GND it must read 3.8 V or more and no more than 0.5 V below the 5 V
pin, and the shunt under 0.3 V ("Check the supply and the clock"). Across the 10 Ω shunt, expect
tens of millivolts: on our fourth board, at 16 MHz and 5 V, it read 81.9 mV, so the chip took
8.2 mA, with 4.68 V on its VCC. Unplug the UNO. If a reading is off, find out why before you go
on: under 1 mV across the shunt, the wire is open or the chip does not run. If the header has
sockets, push a short piece of solid wire into A0 and another into a GND socket, for the hook and
the clips to hold. Then measure as "Probes on a board you did not build" says, unplug the UNO
again, and put the trigger probe's ground clip on GND, then its tip on A0, which is PC0.
With no amplifier, the pickup's coax cable goes to channel 1 through the 50 Ω terminator. Then plug
the UNO back in and run the commands of "The pickup with no amplifier", with the UNO's port in place
of COM5. That section also says how we ran the amplifier at 16 MHz.

We have not run this repository's spa.py and cpa.py on our UNO clone. The closest case where we ran
them is our fourth board at 16 MHz and 5 V ("At 16 MHz and 5 V, as on an Arduino UNO").

## References

1. NewAE Technology, "CW304 Notduino Target", ChipWhisperer documentation.
   https://chipwhisperer.readthedocs.io/en/latest/Targets/CW304%20Notduino%20Target.html
2. NewAE Technology, "Part 2, Topic 1, Lab B: Power Analysis for Password Bypass (MAIN)",
   SCA101 course, chipwhisperer-jupyter.
   https://github.com/newaetech/chipwhisperer-jupyter/blob/main/courses/sca101/Lab%202_1B%20-%20Power%20Analysis%20for%20Password%20Bypass%20(MAIN).ipynb
3. NewAE Technology, "Part 4, Topic 2: CPA on Firmware Implementation of AES",
   SCA101 course, chipwhisperer-jupyter.
   https://github.com/newaetech/chipwhisperer-jupyter/blob/main/courses/sca101/Lab%204_2%20-%20CPA%20on%20Firmware%20Implementation%20of%20AES%20(MAIN).ipynb
4. NewAE Technology, ChipWhisperer, software/chipwhisperer/analyzer/cpa.py: _pge() and
   _calc_sort_and_rank().
   https://github.com/newaetech/chipwhisperer/blob/94ce5abf010ba276d879042601c2e3ca133a5be0/software/chipwhisperer/analyzer/cpa.py
5. P. C. Kocher, "Timing Attacks on Implementations of Diffie-Hellman, RSA, DSS, and Other
   Systems", Advances in Cryptology, CRYPTO '96, LNCS 1109, Springer, 1996, pp. 104-113.
   https://doi.org/10.1007/3-540-68697-5_9
6. P. Kocher, J. Jaffe, B. Jun, "Differential Power Analysis", Advances in Cryptology, CRYPTO '99,
   LNCS 1666, Springer, 1999, pp. 388-397. https://doi.org/10.1007/3-540-48405-1_25
7. E. Brier, C. Clavier, F. Olivier, "Correlation Power Analysis with a Leakage Model",
   Cryptographic Hardware and Embedded Systems, CHES 2004, LNCS 3156, Springer, 2004,
   pp. 16-29. https://doi.org/10.1007/978-3-540-28632-5_2
8. Microchip, "ATmega48A/PA/88A/PA/168A/PA/328/P Data Sheet", DS40002061B, 2020: the overview, the
   pinouts and pin descriptions, the crystal oscillator, the I/O pins' protection diodes, the fuse
   bits, the absolute maximum ratings, the speed grades, the brown-out levels, the ADC's supply, the
   typical supply and programming currents, the instruction set summary, the ordering information
   and the package drawings. https://www.microchip.com/en-us/product/ATmega328P
9. P. Kocher, J. Jaffe, B. Jun, P. Rohatgi, "Introduction to differential power analysis", Journal
   of Cryptographic Engineering 1(1), 2011, pp. 5-27, open access, sections 2 and 6.
   https://doi.org/10.1007/s13389-011-0006-y (a copy is in [stuff/](stuff/))
10. Siglent, SDS1000X-E series digital oscilloscopes, and "Digital Oscilloscopes Programming
    Guide", EN02E: the commands our programs send, and pages 248 and 249 (how codes become volts).
    https://www.siglent.com/int/products-overview/sds1000x-e/ and
    https://oss.siglent.com/English_content/Document/Oscilloscope/SDS1000%20Series%26SDS2000X%26SDS2000X-E_ProgrammingGuide_EN02E.pdf
11. Siglent, "SDS1000X-E & SDS1000X-U Digital Oscilloscope User Manual", UM0101E-E05A, July 2020:
    page III (the protective earth, static electricity), page IX (the power cord and the front panel
    terminals), pages 6 to 8 (compensating a probe, its ground clip on the ground terminal before
    its tip goes on the output), page 24 (the frequency counter), page 60 (the trigger sources),
    page 126 (Math, addition or subtraction), page 155 (the screen's grid of 14 by 8 divisions) and
    page 192 (the USB and LAN settings).
    https://www.siglent.com/wp-content/uploads/2024/08/SDS1000X-ESDS1000X-U_UserManual_UM0101E-E05A.pdf
12. Tektronix, "ABCs of Probes", primer 60W-6053-17, June 2024: pages 4 and 5 (safety), 18 and 19
    (active probes, differential measurements), 21 (floating measurements, floating the
    oscilloscope) and 32 (static discharges).
    https://download.tek.com/document/ABCs-of-Probes-Primer-60W-6053-17.pdf
13. J. van Woudenberg, C. O'Flynn, "The Hardware Hacking Handbook: Breaking Embedded Security with
    Hardware Attacks", No Starch Press, November 2021: chapter 2 (Digital Oscilloscope) and
    chapters 8 to 12 (power analysis).
    https://nostarch.com/hardwarehacking
14. T. Fischl, USBasp, and its Readme.
    https://www.fischl.de/usbasp/ and https://www.fischl.de/usbasp/Readme.txt
15. AVRDUDE, and its manual for version 8.1: section A.1.4.2, "Linux USB Permissions".
    https://github.com/avrdudes/avrdude and https://avrdudes.github.io/avrdude/8.1/avrdude_34.html
16. Zadig. https://zadig.akeo.ie/
17. GCC (avr-gcc) and AVR-LibC. https://gcc.gnu.org/ and https://github.com/avrdudes/avr-libc
18. FTDI, "VCP Drivers". https://ftdichip.com/drivers/vcp-drivers/
19. Arduino, ArduinoCore-avr, release 1.8.8: bootloaders/optiboot/optiboot_atmega328.hex
    (optiboot, under the GNU General Public License), and the Makefile in the same folder, whose
    lines 219 to 222 set 16 MHz and 115200 baud for it.
    https://github.com/arduino/ArduinoCore-avr/blob/1.8.8/bootloaders/optiboot/optiboot_atmega328.hex
20. Siglent, "SIGLENT Probe Data Sheet", EN02C, and an older edition, "SIGLENT Series Probe", which
    also gives the 1X bandwidth, in a copy at a distributor: the PP215 on the second page of each.
    https://oss.siglent.com/English_content/Document/Oscilloscope/Probe_DataSheet_EN02C.pdf and
    https://www.welectron.com/mediafiles/datasheets/siglent/Siglent_Probe_Datasheet-Web.pdf
21. NewAE Technology, "Overview and Comparison", Capture, ChipWhisperer documentation.
    https://chipwhisperer.readthedocs.io/en/latest/Capture/overview.html
22. National Institute of Standards and Technology, "Advanced Encryption Standard (AES)", FIPS
    197-upd1, 2001, updated 9 May 2023. https://doi.org/10.6028/NIST.FIPS.197-upd1 (a copy is in
    [stuff/](stuff/))
23. J. Daemen, V. Rijmen, "AES Proposal: Rijndael", document version 2, AES algorithm submission,
    September 1999, section 5.1.
    https://csrc.nist.gov/csrc/media/projects/cryptographic-standards-and-guidelines/documents/aes-development/rijndael-ammended.pdf
24. National Institute of Standards and Technology, Cryptographic Algorithm Validation Program:
    L. E. Bassham III, "The Advanced Encryption Standard Algorithm Validation Suite (AESAVS)",
    2002, and the AES Known Answer Test vectors, KAT_AES.zip.
    https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/block-ciphers
25. PyCryptodome. https://www.pycryptodome.org/
26. K. Papagiannopoulos, N. Veshchikov, "Mind the Gap: Towards Secure 1st-Order Masking in
    Software", Constructive Side-Channel Analysis and Secure Design, COSADE 2017, LNCS 10348,
    Springer, 2017, pp. 282-297, section 3.3. https://doi.org/10.1007/978-3-319-64647-3_17 (the
    authors' version: https://eprint.iacr.org/2017/345)
27. J. L. Massey, "Guessing and Entropy", Proceedings of the 1994 IEEE International Symposium on
    Information Theory, Trondheim, Norway, June 1994, p. 204.
    https://doi.org/10.1109/ISIT.1994.394764
28. F.-X. Standaert, T. G. Malkin, M. Yung, "A Unified Framework for the Analysis of Side-Channel
    Key Recovery Attacks", Advances in Cryptology, EUROCRYPT 2009, LNCS 5479, Springer, 2009,
    pp. 443-461, section 3.1. https://doi.org/10.1007/978-3-642-01001-9_26 (section 4.1 in the
    extended version: https://eprint.iacr.org/2006/139)
29. Bus Pirate, "Hardware Design (6 REV 2)" and the command reference.
    https://docs.buspirate.com/docs/hardware/bp6rev2/hardware/ and
    https://docs.buspirate.com/docs/command-reference/
30. Mill-Max, catalog page 165: pin receptacles for 0.015 in to 0.025 in pins, series 0132.
    https://www.mill-max.com/sites/default/files/external/catalog/2021-02/153-201.pdf
31. ITU-R, Recommendation BS.450-4, "Transmission standards for FM sound broadcasting at VHF",
    October 2019: the deviation, the pre-emphasis and the stereo pilot.
    https://www.itu.int/rec/R-REC-BS.450-4-201910-I/en
32. Mini-Circuits, "Plug-In RF Transformer T1-1T-X65+", data sheet, Rev. C.
    https://www.minicircuits.com/pdfs/T1-1T-X65+.pdf
33. NewAE Technology, "CW501 Differential Probe", ChipWhisperer documentation.
    https://chipwhisperer.readthedocs.io/en/latest/Tools/CW501%20Differential%20Probe.html
34. Murata, "Why does acoustic noise occur in ceramic capacitors, and does this have any effect on
    reliability?", Capacitors FAQ.
    https://www.murata.com/en-us/support/faqs/capacitor/ceramiccapacitor/char/0020
35. Murata, "What is the difference in the features and applications between the high dielectric
    type (X5R/X6S/X7R etc.) and the temperature compensating type (COG/U2J etc.)?", Capacitors FAQ.
    https://www.murata.com/en-us/support/faqs/capacitor/ceramiccapacitor/char/0017
36. Panasonic Industry, "Thin Film vs. Thick Film Resistors: An Engineer's Complete Guide", 2026.
    https://industrial.panasonic.com/sa/ds/ss/technical/b29
37. NewAE Technology, "CW502 Low Noise Amplifier", ChipWhisperer documentation: its power, typical
    performance and schematic.
    https://chipwhisperer.readthedocs.io/en/latest/Tools/CW502%20Low%20Noise%20Amplifier.html
38. NXP Semiconductors, "BGA2801 MMIC wideband amplifier", product data sheet, Rev. 5, 13 July
    2015: table 4 (limiting values) and table 9 (input power at 1 dB gain compression), in a copy
    archived in 2025.
    https://web.archive.org/web/20251012163939/https://www.nxp.com/docs/en/data-sheet/BGA2801.pdf
39. NewAE Technology, "Simple Differential Probe" (NAE-DIFFPROBE), product data sheet NAE-HPROBE-15,
    last updated 13 February 2018: pages 1 and 2 (its features, usage and power), page 3 (its
    schematic) and page 4 (its typical bandwidth).
    https://media.newae.com/datasheets/NAE-DIFFPROBE_datasheet.pdf
40. NewAE Technology, "CW503 Probe Power Supply", ChipWhisperer documentation.
    https://chipwhisperer.readthedocs.io/en/latest/Tools/CW503%20Probe%20Power%20Supply.html
41. Analog Devices, "AD8129/AD8130 Low Cost 270 MHz Differential Receiver Amplifiers", data sheet,
    Rev. C: pages 3, 5 and 7 (the differential operating range), pages 4, 6 and 8 (the input bias
    current) and table 4 (the absolute maximum ratings).
    https://www.analog.com/media/en/technical-documentation/data-sheets/AD8129_8130.pdf
42. S. P. Skorobogatov, "Semi-invasive attacks: A new approach to hardware security analysis",
    technical report UCAM-CL-TR-630, University of Cambridge, Computer Laboratory, April 2005, based
    on his PhD thesis: section 4.4, pages 58 and 59.
    https://www.cl.cam.ac.uk/techreports/UCAM-CL-TR-630.pdf
43. Tektronix, "CT-1 and CT-2 Current Transformer Instructions", 070-7957-02: pages 2, 6 and 9.
    https://download.tek.com/manual/070795702web.pdf
44. S. B. Örs, E. Oswald, B. Preneel, "Power-Analysis Attacks on an FPGA: First Experimental
    Results", Cryptographic Hardware and Embedded Systems, CHES 2003, LNCS 2779, Springer, 2003, pp.
    35-50, section 4.2. https://doi.org/10.1007/978-3-540-45238-6_4
45. R. Velegalati, J.-P. Kaps, "DPA Resistance for Light-Weight Implementations of Cryptographic
    Algorithms on FPGAs", Field Programmable Logic and Applications, FPL 2009, IEEE, 2009,
    pp. 385-390, section 4.3. https://doi.org/10.1109/FPL.2009.5272260
46. D. Bellizia, B. Udvarhelyi, F.-X. Standaert, "Towards a Better Understanding of Side-Channel
    Analysis Measurements Setups", Smart Card Research and Advanced Applications, CARDIS 2021,
    LNCS 13173, Springer, 2022, pp. 64-79, sections 3.2 to 4.
    https://doi.org/10.1007/978-3-030-97348-3_4 (the authors' copy:
    https://perso.uclouvain.be/fstandae/PUBLIS/269.pdf)
47. A. Abdulgadir, J.-P. Kaps, A. Salman, "Enhancing Information Security Courses With a Remotely
    Accessible Side-Channel Analysis Setup", Great Lakes Symposium on VLSI, GLSVLSI 2022, ACM,
    2022, pp. 531-536, section 3. https://doi.org/10.1145/3526241.3530347 (the authors' copy:
    https://cryptography.gmu.edu/download.php?docid=2676)
48. Riscure, "Current Probe", Inspector data sheet, 2011: pages 2 to 4, in a copy archived in 2013.
    https://web.archive.org/web/20130606041557/http://www.riscure.com/benzine/documents/CurrentProbe.pdf
49. Keysight Technologies, "DS1201A Passive Current Probe", data sheet, 2024.
    https://www.keysight.com/content/dam/keysight/en/doc/ungate/data-sheets/DS1201A-Passive-Current-Probe.pdf
50. A. U. Danis, B. Örs, "Differential power analysis attack considering decoupling capacitance
    effect", European Conference on Circuit Theory and Design, ECCTD 2009, IEEE, 2009, pp. 359-362
    (abstract). https://doi.org/10.1109/ECCTD.2009.5274996
51. C. O'Flynn, Z. Chen, "A Case Study of Side-Channel Analysis Using Decoupling Capacitor Power
    Measurement with the OpenADC", Foundations and Practice of Security, FPS 2012, LNCS 7743,
    Springer, 2013, pp. 341-356, sections 5 and 6. https://doi.org/10.1007/978-3-642-37119-6_22 (the
    authors' copy, archived in 2016:
    https://web.archive.org/web/20160322013915/http://newae.com/files/OFLYNN_FPS_2012_web.pdf)
52. M. Stephan, "Using a Balun for Current-Based Side Channel Attacks", 31 October 2023.
    https://www.limpkin.fr/index.php?post/2023/10/26/Using-a-1%3A8-Balun-for-Current-Based-Side-Channel-Attacks
53. M. Stephan, side_channel_amplifier, design files, MIT license.
    https://github.com/limpkin/side_channel_amplifier
54. R. Korkikian, M. Stephan, "Understanding physics to break AES encryption with custom
    side-channel hardware", hardwear.io Netherlands, 3 November 2023: slides 34, 38, 49, 53, 56, 57
    and 60, in a copy archived in 2024, and the video.
    https://web.archive.org/web/20240519183508/https://www.hardwear.io/netherlands-2023/presentation/understanding-physic-to-break-aes-encryption-with-custom-side-channel-hardware.pdf
    and https://www.youtube.com/watch?v=22qQDQXWq4E
55. C. O'Flynn, "Power Analysis for Cheapskates", white paper, Black Hat Abu Dhabi 2012: pages 14 to
    17, 25, 26 and 31.
    https://media.blackhat.com/ad-12/O'Flynn/bh-ad-12-for-cheapskates-o'flynn-WP.pdf
56. hunz, "Finding the key in the haystack: A practical guide to Differential Power Analysis", 26C3,
    30 December 2009, and its slides: page 20.
    https://fahrplan.events.ccc.de/congress/2009/Fahrplan/events/3631.en.html and
    https://fahrplan.events.ccc.de/congress/2009/Fahrplan/attachments/1502_dpa_slides_26c3.pdf
57. A. Spruyt, A. Milburn, "ScaCheapier: Power Side Channel Analysis on the cheapiest", workshop,
    35C3, December 2018.
    https://events.ccc.de/congress/2018/wiki/index.php/Session:ScaCheapier
58. David Reguera Garcia aka Dreg, Clara Contreras Nevares aka Skayara, "Breaking AES for the Price
    of a Kebab: DIY Side-Channel Power Analysis Without a ChipWhisperer", 40C3, 28 December 2026.
    https://fahrplan.events.ccc.de/congress/2026/fahrplan/event/40c3-2800-breaking-aes-for-the-price-of-a-kebab-diy-side-channel-power-analysis-without-a-chipwhisperer/

To read more:

- S. Mangard, E. Oswald, T. Popp, "Power Analysis Attacks: Revealing the Secrets of Smart
  Cards", Springer, 2007: chapter 5 for SPA, chapter 3 for the power models, chapter 4 for the SNR
  and chapter 6 for CPA. https://doi.org/10.1007/978-0-387-38162-6

Our Python code is built on NumPy, PyVISA and PyVISA-py, PyUSB, libusb, libusb-package and
pySerial.
