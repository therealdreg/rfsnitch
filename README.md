# rfsnitch

rfsnitch teaches side-channel power analysis from scratch: how to read a secret out of a chip from
the electric current it draws. That current rises and falls with everything the chip does, also when
it works on a secret. In the first lesson, SPA, you take a password out of a chip. In the second,
CPA, you take an AES key, the secret number the chip encrypts messages with. You need no background
in electronics. With only a PC you can run the second attack on our captures, the recordings that we
made of our chip ([No bench yet? Attack our captures](#no-bench-yet-attack-our-captures)). To run
both attacks on your own bench, you will solder a board.

![Seven traces, one for each character of the password](docs/img/probe_spa_9_each_character.png)

The first lesson in one picture, from our bench. The chip checks a password one character at a time
and stops at the first wrong one. Each red line is a subtraction: what we recorded in an attempt
whose last character is right, minus its reference, what we recorded with a wrong character there.
The line starts to move at its black mark, right after the chip compares that character, and each
mark stands 1.25 µs (millionths of a second) later than the one above it. With a wrong character the
line would stay almost flat, so the chip gives its password away: `dr3gcl4`. The small bump near
3 µs, the same in every line, says nothing about the character.

A small resistor in the wire that feeds the chip turns the current into a voltage, and an
oscilloscope, an instrument that draws how a voltage changes with time, records it. Both lessons use
a plain oscilloscope probe, the lead that joins the instrument to the board, on NewAE's Notduino
board [1]. Then you run the same attacks through our pickup: a capacitor and a small RF transformer
across the resistor. The transformer, a Mini-Circuits T1-1T-X65+, is two separate coils of wire, and
only changes in the voltage get from one to the other. RF means radio frequency: these transformers
are made for radio signals, which change fast, as the chip's current does. When the voltage that
feeds the whole board goes slowly up and down, very little of that gets through the transformer,
while the probe of the lessons sees it. The transformer is the snitch in our name: a snitch tells
other people's secrets. Later parts run the chip twice as fast and try a differential probe, which
has two tips. Our own printed circuit board has the pickup already soldered ("The rfsnitch PCB").
Real boards, more transformers and RF probes of our own will follow.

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
| Run an attack today, with only a PC | [No bench yet? Attack our captures](#no-bench-yet-attack-our-captures) |
| Understand the two attacks, with no hardware | [How it works](#how-it-works), then [the SPA lesson](#lesson-1-spa-a-password-from-the-power-trace) and [the CPA lesson](#lesson-2-cpa-an-aes-key-from-many-power-traces). Leave out "Run the SPA yourself", "See your own traces" and "Run the CPA yourself" |
| Find out what to buy, or if you can use what you have: another oscilloscope, an Arduino UNO, a sound card | [You need](#you-need), then [Questions that everybody asks](#questions-that-everybody-asks) |
| Run both attacks with an oscilloscope and its two probes | [How it works](#how-it-works), [The oscilloscope's ground](#the-oscilloscopes-ground) and [Set up the bench](#set-up-the-bench), step by step, then the two lessons |
| Run them through our pickup too | The lessons first, then [What to buy first](#what-to-buy-first) and [The pickup: a transformer and a capacitor](#the-pickup-a-transformer-and-a-capacitor) |
| Use the rfsnitch PCB, our pickup already soldered | The lessons first, then [The rfsnitch PCB](#the-rfsnitch-pcb) |
| Protect a chip | The lessons first, then [How to stop these attacks](#how-to-stop-these-attacks) |
| Cure a run that fails | [If spa.py does not find the password](#if-spapy-does-not-find-the-password) or [If cpa.py does not find the key](#if-cpapy-does-not-find-the-key), then [Setup problems we met](#setup-problems-we-met) |
| Try a board that was not built for this | Both lessons and our pickup first, then [Real targets](#real-targets) |

Four parts are experiments of ours, and you need them neither for the lessons nor for the pickup:

- [Experiments with the probe](#experiments-with-the-probe), with
  [The parasite radio](#the-parasite-radio) at its end.
- [At 16 MHz and 5 V, as on an Arduino UNO](#at-16-mhz-and-5-v-as-on-an-arduino-uno).
- [A differential probe: NewAE's CW501](#a-differential-probe-newaes-cw501).
- [NewAE's CW502 amplifier](#newaes-cw502-amplifier).

[The setups side by side](#the-setups-side-by-side) compares eight ways to measure one chip, and
[What to buy first](#what-to-buy-first) says which of them we advise.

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
  side is GND (ground), the point that the board calls 0 V. A voltage "against GND" is one measured
  from GND. Current flows only around a closed loop: out of the plus side, through the chip and back
  to GND.
- A resistor holds back the current. Its size is its resistance, in ohms (Ω). A path from VCC to GND
  that holds back almost no current is a short circuit: a large current can flow through it and
  damage the board.
- An oscilloscope (scope for short) draws how a voltage changes with time. One recording is a
  capture, and the line it draws is a trace: a power trace when it follows a chip's current. We also
  count captures as traces: 300 traces are 300 captures.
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

<details>
<summary>The oscilloscope and what it shows: sample, division, channel, trigger, 10X, amplifier, DC, AC, peak to peak, filter, bandwidth limit, coax, SMA, BNC, terminator, dB, multimeter</summary>

The picture of a real screen in "The oscilloscope and the trigger" shows a division, the trigger and
channel 1.

- A sample is one measurement of the voltage. 500 MSa/s means 500 million samples a second, one
  every 2 ns.
- A division is one square of the screen's grid: at 0.1 V per division it is 0.1 V tall, and at 2 µs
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
- A 50 Ω terminator is a small plug that puts 50 Ω across an input. The pickup that you build needs
  one, and a passive probe does not.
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
  is a minus sign. Next to 8, 10 and 12, the number 26 is at (26 - 10) / 2 = 8 sigma.
- The rms is a kind of average size of a wiggle that goes above and below zero.
- M is how many captures spa.py averages for each attempt. M = 1 is the least.
- The correlation, r, tells how well two lists of numbers move together: 1 when they go up and down
  exactly in step, -1 when one goes up exactly as the other goes down, and near 0 when they have
  nothing to do with each other.

</details>

## How it works

### Side channels

A chip that checks a password replies OK or FAIL. A chip that encrypts gets a message, scrambles it
with a secret number, the key, and replies with the scrambled message, the ciphertext. Without the
key nobody can read the message, and whoever has the key can read every message. Our chip does this
with AES, the Advanced Encryption Standard.

While a chip works, it also shows things nobody wanted it to show: how long it takes, how much
current it draws, the radio waves it sends out. Each of these is a side channel, and an attack that
reads a secret through one is a side-channel attack. Our attacks read the current. The chip's supply
stays near 3.3 V, so the power that the chip uses, voltage times current, rises and falls with its
current. That is why such attacks are called power analysis.

You will do two kinds. Simple Power Analysis (SPA) [5] reads the secret from the shape of the power
traces, and finds the password. Correlation Power Analysis (CPA) [6] uses statistics over many
captures, and finds the AES key.

Paul Kocher showed in 1996 that the time an operation takes can reveal a key [7]. In 1999 he, Joshua
Jaffe and Benjamin Jun showed that the power a chip uses can reveal it too [5]. Their attack with
statistics is Differential Power Analysis (DPA). Our second lesson uses CPA, which came later, in
2004 [6].

CPA works on real products too. In 2017 a team published how they got the AES keys that protect the
updates of Philips Hue lamps, with a CPA among their attacks and equipment that cost a few hundred
dollars [8].

### Why the current follows the work

A microcontroller works in tiny steps, one at each tick of its clock, and ours ticks 8 million times
a second (8 MHz). The ATmega328P is a CMOS chip [9]: it is built from transistors, tiny switches
that turn on and off. Each time one switches, a little electric charge moves, and the current the
chip takes from its supply changes with it [10]. At every tick many switches move at once, so the
current comes in short bursts. Different work moves different switches. An addition, for example,
may use other circuits than the copy of a value into a register (a tiny memory inside the chip), so
the two can draw different currents [10]. The data counts too.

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
current flows through a small resistor, R1 (2), which turns it into a voltage. A probe (3) takes the
voltage on the chip's side of R1 to channel 1 of the oscilloscope (4), which shows only the changes.
A second probe (5) tells the oscilloscope when to record. The yellow line on the screen is a real
capture: it has deep dips while the chip works, and only small ones while the chip waits. If a word
in the drawing is new, go on: the sections below explain the resistor, the steady part of a voltage
and the trigger.

![The serial adapter feeds the chip through the shunt, and a probe takes the voltage to the screen](docs/img/setup_probe.png)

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
chip's GND pins and the black wire of the drawing above. (On our board T.VCC reads about 3.07 V,
lower than in this example: another resistor, R5, comes before the shunt and takes a share too, as
"The shunt's size" says.)

The supply's end of the shunt hardly moves, so one probe is enough, with its tip on the other end,
T.VCC, and its ground clip on GND. Never put the clip on the shunt: "The oscilloscope's ground" says
why. A larger shunt makes the dips bigger, but it leaves the chip less voltage. Everything between
the shunt and the screen only carries those changes. Water in a pipe gives the same picture, with
the pressure as the voltage:

![A shunt and Ohm's law, next to water in a narrow pipe](docs/img/concept_shunt.png)

### The capacitor

A capacitor is two metal plates with an insulator between them, a layer that lets no current
through. When the voltage across it changes, charge piles up on one plate and leaves the other, and
while that happens a current flows in the wires on both sides. When the voltage stops changing, the
current stops. Two parts are in series when they are in the same wire, one after the other. A
capacitor in series lets changes through and blocks a current that stays steady, called DC (direct
current). A stretchy wall across a water pipe does the same:

![A capacitor as a stretchy wall in a water pipe](docs/img/concept_capacitor.png)

The oscilloscope has such a capacitor in its input, and a setting called AC coupling puts it in the
signal's path. AC means alternating current, the part that changes. The lessons use AC coupling with
the 10X probe, because T.VCC is at about 3 V and the chip moves it by only about 0.1 V. With the
steady 3 V gone, we can set each square of the screen, a division, to 0.1 V, and the changes are
about one square tall. In the drawing the same dips are on the left, before the capacitor, and on
the right, after it:

![What a capacitor in series lets through](docs/img/concept_ac.png)

A capacitor's size, its capacitance, is in farads (F): 1 µF is a millionth of a farad, 1 nF a
thousandth of a µF, and 1 pF a thousandth of a nF.

Capacitors have a second job. One that goes from the supply to GND is a small tank of charge. It
fills up to the supply's voltage, and then no more current flows into it. When the chip takes a
burst of current, the tank gives it at once, and then the supply slowly fills the tank again.

It matters on which side of the shunt the tank is. On the supply's side, the burst goes through the
shunt, and we see it. On the chip's side, the tank would feed the chip directly, and the shunt would
see only the slow refill:

![A capacitor as a tank, on each side of the shunt](docs/img/concept_tank.png)

On our board, C1 to C7 are such tanks, all on the supply's side ("The board").

### The oscilloscope and the trigger

While it waits for the trigger, an oscilloscope measures the voltage all the time, one sample after
another. But it keeps only a short stretch: one capture. The trigger tells it which one. Just before
the chip starts the work we want to see, our firmware puts a short pulse on the chip's pin PC0: the
pin's voltage goes up, and a moment later down again. A second probe, the trigger probe, takes this
pulse to the oscilloscope's trigger input, EXT. When the voltage at EXT rises, the oscilloscope
calls that moment time 0 and keeps the samples around it, some from before and most from after.

So time 0 is almost the same point of the program in every capture, and we can lay one capture over
another and compare them. A chip in a real product gives no such pulse; ours does, to keep the
lessons simple ("What made this easy, and what a real device changes").

spa.py and cpa.py, the programs of the two lessons, run all this from the PC. They set the
oscilloscope up, and then they repeat the same steps for each capture. The drawing shows the steps
of spa.py, numbered in order, and under them the part that the oscilloscope keeps:

![The PC, the chip and the oscilloscope, joined by six numbered arrows, and under them one capture against time](docs/img/concept_capture.png)

cpa.py sends a message in place of the password, and gets the ciphertext back. Both programs talk to
the chip through the USB-serial adapter, and to the oscilloscope over USB, as in the drawing, or
over the LAN (a local network).

This is the real screen of our oscilloscope after a run of the first lesson. The numbers name its
main parts:

![The oscilloscope's screen after a run of spa.py, with eight numbers around it](docs/img/screen_labels.png)

1. The trace: how the voltage at T.VCC changes with time, from left to right.
2. One square of the grid is one division: here 2 µs wide and 100 mV tall. We added the white frame.
3. The blue triangle at the top: time 0, the moment of the trigger.
4. The yellow 1 at the left: the height of 0 V on channel 1.
5. `M 2.00us/`: 2 µs a division. `Delay:10.0us`: the middle of the screen is 10 µs after the
   trigger.
6. `Sa 500MSa/s`: 500 million samples a second. `Curr 14.0kpts`: 14,000 samples in this capture.
7. `Edge`, `EXT`, `150 mV`: the trigger comes when the voltage at EXT rises past 0.15 V.
8. `AC1M`: channel 1 is in AC coupling, and its input's resistance is 1 MΩ. `B`: its bandwidth limit
   is on, a filter that weakens what is faster than 20 MHz. `10X`: it expects a probe at 10X.
   `100mV/`: 100 mV a division. The `20mV` under it is the offset, which the next section explains.

The red `Stop` is normal: spa.py stops the oscilloscope after each capture. The other words with no
number can wait. On any oscilloscope's screen, find first how wide and how tall one square is.

### The oscilloscope records a window of voltages

The oscilloscope records each sample as a whole number, a code. The codes are like the marks of a
ruler: each voltage gets the nearest one, and the ruler covers only a window of voltages. Our
SDS1202X-E uses 250 codes, 25 for each division, so its window is 10 divisions tall [11]. At the
lessons' 0.1 V a division that is 1 V in all, and 0.1 V / 25 = 4 mV from one code to the next. The
volts per division sets how tall the window is, and the offset moves it up or down.

A trace that goes past the window comes out clipped: it is flat where its peaks were, and those
peaks are lost. The screen shows only 8 of the 10 divisions [12], so a trace that stays on the
screen is not clipped, and the flat parts of a clipped one are out of sight. Here is a trace inside
the window, on the left, and one that goes past it, on the right:

![A trace inside the oscilloscope's window, and one past it, clipped](docs/img/concept_window.png)

spa.py and cpa.py move the offset so that the signal is in the middle of the window, and they warn
when samples clip or come close to its edges. The cure is a larger volts per division, which makes
the window taller: "If spa.py does not find the password" says how. Go up one step at a time,
because a larger scale also records more of the oscilloscope's own noise ("A bigger shunt: more
signal, and more noise").

## No bench yet? Attack our captures

You can run the attack of the second lesson, the CPA, with only a PC, before you have a bench (the
board, the oscilloscope and the cables between them). The file
[cpa_300_traces.npz](https://github.com/therealdreg/rfsnitch/releases/download/captures/cpa_300_traces.npz),
21 MB, holds 300 captures of our chip. In each one the chip encrypts (scrambles) a different random
message, always with the same key. The file also has each message and the chip's answer, the
encrypted message. It does not have the key: the attack finds it.

The steps are for Windows. On Linux or macOS, read "If you use Linux or macOS" first: it says what
changes in them.

1. Install Python, which runs our programs, from https://www.python.org/downloads/. Any version from
   3.11 to 3.15 will do. The button there gives Python's install manager. It may offer to install
   Python at once. If not, it fetches Python itself the first time that you type `python`. If it
   asks questions, press Enter at each.
2. Open PowerShell, the window where you type commands: type PowerShell in the Start menu and press
   Enter. In it, follow "Get the code" and "Install the Python packages", then come back here for
   step 3. If you have never installed a program called Git, take the ZIP, as "Get the code" says.
   You need nothing else from "What to install".
3. In the same window, type these two lines, or copy each one from here and paste it there with
   Ctrl+V. The first one downloads the file into the `rfsnitch` folder, and the second one runs the
   attack on it with our program cpa.py:

```
curl.exe -L -o cpa_300_traces.npz https://github.com/therealdreg/rfsnitch/releases/download/captures/cpa_300_traces.npz
venv\Scripts\python cpa.py --load cpa_300_traces.npz --every 100
```

On Linux and macOS, type `curl` in place of `curl.exe`, and `venv/bin/python` in place of
`venv\Scripts\python`.

After a few seconds cpa.py prints this, with a table in the middle that we leave out here:

```
100 traces: 64c6d767636c692d340263332dc56579 does not check out, 1 s
200 traces: 64723367636c342d345b63332d6b6579 does not check out, 3 s
300 traces: 64723367636c342d343063332d6b6579 checks out, 4 s
key: 64723367636c342d343063332d6b6579
key as text: dr3gcl4-40c3-key
found with 300 traces in 4 s
```

cpa.py calls each capture a trace. It attacks the first 100, then the first 200, then all 300, and
each time prints the key that it found. The key is 16 bytes, numbers from 0 to 255, and each byte
takes two digits, where `a` to `f` are digits too. Compare the three keys: with 100 captures 11
bytes are right, with 200 all but one, and with 300 the whole key. `checks out` means that this key
turns the first message into the chip's answer to it. `key as text` writes each byte as a character:
`64` is "d", `72` is "r". The seconds depend on your PC.

If cpa.py says `No such file or directory` or `not a file of cpa.py --save`, the file is missing or
did not arrive whole: type the first line again. If PowerShell says that it could not load the
module `venv`, or if the message on Linux or macOS names `venv/bin/python`, go into the `rfsnitch`
folder, as "Get the code" says, and type both lines again.

Now put `--traces 200` in place of `--every 100`. cpa.py then takes only the first 200 captures, too
few here, and no key checks out. With `--every 10` it attacks the first 10, the first 20 and so on.
More and more bytes come out right, though one can go wrong again, until the whole key is there with
240.

"How it works" gives the idea of this attack, and "Lesson 2, CPA: an AES key from many power traces"
explains each step. The lesson prints the run that made this file, so "What cpa.py prints" explains
your table too. The first lesson has no such file: its program, spa.py, chooses each attempt from
what it found before, so it needs the chip.

## The oscilloscope's ground

If you only want to read the lessons, go on with "Lesson 1, SPA: a password from the power trace".
Before you touch an oscilloscope, read these rules. The rest of this section explains them.

1. Plug the oscilloscope into a wall socket with an earth contact, and never cut that contact off.
2. On the board, put every ground clip on GND. On any other point it can make a short circuit.
3. Put the ground clip on first, then the probe's tip. Take the tip off first, then the clip.
4. Turn the board off before you move a probe, a wire or a part, and before you solder: unplug the
   serial adapter from the PC, or whatever else powers the board.
5. Never probe inside anything that plugs into a wall socket, such as a phone charger.

A probe measures the voltage between two points: its tip and its ground clip. The clip is at the end
of the ground lead, the wire at the probe's side.

Three names in this section are easy to mix up. They are three different things until a wire joins
them:

- GND is the board's 0 V, the minus side of its supply.
- The oscilloscope's ground is its metal: the ring around each of its inputs, and every ground clip.
- Earth is the soil under the building. A wire of the building joins it to the earth contact of the
  wall sockets, to protect people from electric shock. In the US that contact is called ground too.
  This page always calls it earth.

### Every ground clip is the same wire

Each input of the oscilloscope (channel 1, channel 2 and EXT) is a BNC socket: a contact in the
middle for the signal, and a metal ring around it. Inside, a metal frame joins every ring. The mains
cable, the cable to the wall socket, has an earth wire that joins that frame to the socket's earth
contact, and through the building's wiring to earth [12].

On a probe, the ground clip is joined to the metal ring of the probe's plug, and so is every other
metal part you can touch. Only the two parts that carry the signal are not: the tip, and the pin
inside the plug [13]. (A drawing in "First steps with the oscilloscope" shows the parts of a probe.)
Once the probe is plugged in, the plug's ring touches the input's ring. So on our oscilloscope every
ground clip is the same wire, the oscilloscope's ground, no matter which input its probe is in. The
shield of a coax cable on an input is that ground too. Most oscilloscopes are built this way. Some
keep their ground apart from earth, and their manual says so [13].

![Every ground clip is the same wire](docs/img/ground_one_wire.png)

The board's GND is a different wire until something joins it to the oscilloscope's ground. On the
bench of the lessons, two things do. The ground clips of both probes are on the board's GND. And USB
joins them too: a USB cable has a ground wire inside, and the oscilloscope and the serial adapter,
which powers the board, are both plugged into the PC.

### <a id="a-ground-clip-on-anything-but-gnd-makes-a-short-circuit"></a>A ground clip goes only on GND

Two ground clips on two points at different voltages join those points through the oscilloscope, and
a current flows through it [14]. That is a short circuit: a path that holds back almost no current,
so a large current can flow, and it can damage the board or the probe [14].

On our bench the board's GND is already joined to the oscilloscope's ground. There one clip alone,
on a point other than GND, can make the same short circuit. So never put one probe across the shunt,
its tip on one end and its clip on the other. Both ends are near the supply's 3.3 V, and the clip
would join either of them to GND through the oscilloscope. Follow this rule even when nothing seems
to join the board's GND to the oscilloscope's ground. The earth wires of a desktop PC and of the
oscilloscope can join them, and one more cable or probe can too.

![A ground clip on the shunt makes a short circuit](docs/img/ground_short.png)

A multimeter is different: it may go across the shunt. On its own battery, and with no other cable,
it is joined to nothing else, and when it measures volts it lets almost no current through. Set it
to DC volts, with its black lead in the socket marked COM and its red lead in the one marked V. Then
you can put one lead on each end of the shunt, as "Check the supply and the clock" asks in the part
on 16 MHz.

### <a id="never-cut-the-earth-off"></a>Keep the oscilloscope on an earthed socket

Plug the oscilloscope into a wall socket with an earth contact, as its manual asks [12]. A power
strip or a plug adapter with no earth contact cuts the earth off as a cut wire does [12]. Look for
the earth contact in the socket itself: a third hole or a third pin, or metal strips at its edges. A
socket or a power strip with two holes and nothing else has none, so do not use it for the
oscilloscope.

A contact you can see does not prove that the socket's earth is wired. A simple plug-in socket
tester can show that the earth is missing, but it can also call a bad earth good. If you are not
sure of a socket, ask an electrician to check it.

Some people cut the oscilloscope's earth off on purpose, so that its ground clip can go anywhere
[13]. Do not do it. With no earth, every ring, every metal part and every ground clip of the
oscilloscope takes the voltage of the point that one clip touches. On a circuit fed from the mains
(the power of the wall sockets), that can be hundreds of volts from earth [13]. If you touch that
metal and, at the same time, something joined to earth, such as another instrument's metal, a
current goes through you, and it can kill you. Tektronix, which makes oscilloscopes, calls it "a
dangerous or deadly shock hazard" [13].

![With no earth, the oscilloscope's metal takes the clip's voltage](docs/img/ground_no_earth.png)

With the earth cut off, the danger reaches the PC too, because the USB cable joins the
oscilloscope's ground to the PC's. A laptop on its battery then has the clip's voltage on its metal
and its ports. A desktop PC with an earthed plug is joined to earth by its own mains cable, so there
the USB cable joins the clip's point to earth: a short circuit.

The board of the lessons runs at 3.3 V, from the PC's USB port through the serial adapter, so no
point of it is hundreds of volts from its GND. Keep the oscilloscope on an earthed socket with this
board too: the oscilloscope itself runs from the mains, and its manual warns that any break in the
earth wire "creates a hazardous situation" [12].

### Good habits

- Put a probe on in this order: its plug into the oscilloscope, its ground clip on GND, its tip on
  the point you measure. Take it off in the opposite order: the tip, the ground clip, the plug [13].
  On the Notduino, the ground clip goes on the GND test point next to the RST button, as "The
  probes" shows.
- As far as you can, move probes and clips with the board off, because a tip that slips can make a
  short circuit [14]. Do the same with wires, jumpers and parts. First unplug from the PC what
  powers the board: the serial adapter, or the USBasp, the device that writes into a new chip. Never
  solder on a board that has power: unplug it and take the probes off it.
- Never leave a ground clip hanging loose: it is the oscilloscope's ground, and it can swing onto a
  pin [13]. Keep a probe you do not use away from the board.
- Before you pick up a board or connect a cable, touch the metal ring of one of the oscilloscope's
  inputs, with the oscilloscope plugged into its earthed socket. Static electricity from your body
  can damage the oscilloscope [12] and a probe with an amplifier in it [13].
- Tape the probes' cables and any coax cable to the table, or weigh them down. A cable that hangs
  off the table can catch on your clothes and pull the board and the oscilloscope off it [14]. A
  probe that moves can also slip off its test point: "The probes" says how to check its hook.
- Lay the ground lead of the 10X probe close to the probe's hook. A lead that makes a wide loop
  picks up more radio, and then the attacks can need more captures ("More captures through the 10X
  probe").
- Never probe inside anything that plugs into a wall socket, such as a phone charger. Some of its
  parts can be hundreds of volts from earth [13], and a ground clip on one of them makes a short
  circuit to earth through the oscilloscope.

## <a id="with-only-an-oscilloscope"></a>Set up the bench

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
| 7 | "The front panel", then "Let Python reach the oscilloscope" | It does not matter | findscope.py ends with a line that starts with `scope:`, and the trigger menu has Coupling at DC and Noise Reject at Off |
| 8 | "First steps with the oscilloscope", then "The probes" | Nothing while you put the probes on, then the serial adapter | T.VCC reads between 3.0 V and 3.3 V |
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
optional. The oscilloscope is the expensive part of it: before you buy one, try the second attack
with only a PC ("No bench yet? Attack our captures"). Buy the parts of our pickup later ("What the
pickup needs"), and start without its amplifier, a small board that makes the signal bigger: in our
tests it made no attack faster ("What to buy first").

- A Notduino built from NewAE's CW304 kit [1] as NewAE ships it, with all its capacitors and its
  51 Ω shunt at R1. NewAE lists the kit as discontinued [1].
- If you cannot find a kit, have the bare board made and buy its parts. A PCB maker is a company
  that makes boards from a set of files called Gerbers. Open `NPCB-CWTARG-NOTDUINO-02.zip` in
  NewAE's design files
  (https://github.com/newaetech/chipwhisperer-target-misc/tree/main/cw304_notduino/gerbers), save it
  with GitHub's Download raw file button, and upload it, as it is, to the maker's order page. Fill
  in the form with the values of its README.txt: 7.2 cm x 5.8 cm, material FR4, 1.6 mm thick, finish
  HASL. The board has two copper layers. If the maker asks, the file that ends in `.MILL.GML` is the
  board's outline, and the one that ends in `.NCDRILL.DRD` has its holes. Any color will do: ours is
  purple. Then buy the parts that NewAE's guide lists under "Kit Parts" [1]. The chip there is the
  ATmega328P-PU, the long one with 28 legs. Buy the narrow 28-pin socket, whose two rows are 7.62 mm
  (0.3 inch) apart, push buttons of 6 mm x 6 mm with four legs, and headers with pins 2.54 mm apart.
  The 220 µF capacitors go on printed circles 6.5 mm wide, with their holes 2.54 mm apart. Buy 16 V
  ones, as ours are: the board gets up to 5 V. The list asks for a 2x4 pin header, but its place,
  JP8 and JP9, has four holes in all: a 2x2 one fits, and the lessons use neither.
- An Arduino UNO R3 has the same chip, but no shunt in the chip's supply, so the lessons do not run
  on it as it comes. "An Arduino UNO clone with the ATmega328P in TQFP-32" says how to add a shunt
  to a clone whose chip is the small square one: you lift two of its pins. We have not run spa.py
  and cpa.py on an UNO yet.
- The Siglent SDS1202X-E oscilloscope [11]: spa.py and cpa.py drive this model and no other, over
  USB or the LAN. We have tried it on firmware 1.3.28 only. Siglent's data sheet, linked from the
  page of [11], lists two passive probes and a USB cable as its standard accessories: one probe is
  for channel 1, at 10X, and the other for the trigger input, EXT. The four-channel SDS1104X-E and
  SDS1204X-E have no EXT input [12], so the two programs do not run on them as they are.
- If you have another oscilloscope, somebody who writes Python has to write its driver first, the
  file that sets it up and reads its captures:
  [rfsnitch/scopes/template.py](rfsnitch/scopes/template.py) says what it needs. That oscilloscope
  has to take commands from a PC over USB or the LAN, and our programs use its EXT input for the
  trigger. Every attack of ours in this README ran on our SDS1202X-E, at 500 MSa/s for spa.py and
  250 MSa/s for cpa.py, 8 bits a sample. With no driver you can still read both lessons: their
  figures show our own captures.

The other parts and tools:

| What | How many | What to look for |
|---|---|---|
| 8 MHz crystal | 1 | The part that sets the speed of the chip's clock. With wire legs, which shops call through-hole. The flat parts with no legs, called SMD, do not fit this board. The kit has none |
| 22 pF ceramic capacitor | 2 | They let the crystal run. The chip's data sheet, the document where its maker gives its limits and says how to use it, recommends two equal ones of 12 pF to 22 pF [9]. With wire legs too. The kit has none |
| Six-pin shrouded header, for JP6 | 1 | Two rows of three pins, 2.54 mm apart, with a plastic box around them. A cut in one side of the box, the notch, takes a small bump of the plug, its key, so the plug goes in only one way. The kit has none [1] |
| USBasp [15], with an adapter from its 10-pin cable to a 6-pin plug | 1 | A programmer, a small USB device that writes into a chip. A new chip cannot take our firmware through the serial adapter until the USBasp has written a small program into it, once ("A new chip") |
| USB-serial adapter | 1 | Ours is a DSD TECH SH-U09C5, and the photos of "The serial adapter" fit it. Another one needs a DTR pin, which the PC switches to restart the chip, a supply pin that gives 3.3 V, which powers the board, and a TXD pin at 3.3 V too |
| USB cable | 1, for the oscilloscope: it comes with the SDS1202X-E | Our serial adapter has its own USB plug and needs no cable. Look at yours, and at your USBasp |
| Jumper wires | A few | With a socket at each end, which shops call female to female. One joins the adapter's DTR pin to the board. An adapter that comes with no cable needs four more |
| Multimeter | 1 | With DC volts and ohms |
| Soldering iron with its stand and sponge, solder, side cutters, tweezers, desoldering braid, safety glasses | 1 of each | The stand holds the hot iron each time you let go of it. The sponge, wet, cleans its tip. The solder is a thin wire for electronics, which shops call rosin core. The side cutters trim the legs. The braid takes solder off, and the tweezers pull out the leg of a part while the iron melts its solder |
| Plastic screwdriver | 1 | A small one, for the screw that adjusts the probe ("First steps with the oscilloscope"). Look in the probe's bag first: Siglent's PP215, our probe, comes with a tool for that screw |
| Tape | 1 roll | To hold the cables on the table, and some parts on the board while you solder them |
| USB ports on the PC | 2, free at the same time | For the serial adapter and the oscilloscope. The plug of our adapter is the large flat one, USB-A: a laptop that has only the small USB-C ports needs a USB hub with the large ones |
| Optional: a soldering practice kit | 1 | A small board with parts to solder, to practice on if you have never soldered. An old circuit board works too, but not one from a camera or from anything that plugs into a wall socket: its capacitors can hold a dangerous charge |
| Optional: the probe's ground spring, which Siglent's PP215 comes with, or a coax cable from SMA male to BNC male and one of the kit's two jumpers | 1 | For less noise, after the lessons. The spring goes in place of the ground clip and its long wire. The coax cable, a wire inside a round shield, goes in place of the probe ("Less noise: a ground spring or a coax cable") |

If the serial adapter has a switch or a jumper for 3.3 V and 5 V, set it to 3.3 V before you wire
it. The voltage on a pin of the chip must never be higher than the chip's supply plus 0.5 V [9]. On
some adapters that jumper changes only the supply pin, and TXD stays at 5 V, too much for the chip:
do not use one of those. "The serial adapter" says how to check yours with the multimeter.

You also install some programs on the PC ("What to install"). We use Windows 11: if your PC has
Linux or macOS, read "If you use Linux or macOS" before you buy anything.

### The board

You can build the board first: go on to "Build the board", and come back to this section and the
next before the SPA lesson. They say why the chip's supply is built this way.

This drawing shows the board's supply, from JP4, where the serial adapter feeds it, to the chip:

![The board's supply from JP4 to the chip, drawn](docs/img/setup_supply.png)

Follow the red wire. It goes through R5, then through R1, the shunt, past the T.VCC test point and
into the chip's VCC pin, pin 7. All the other parts between the red wire and the black one, GND, are
capacitors, C6 and C7 too, the two with a plus and a minus. None of them is between R1 and the chip.

A second red wire leaves before R1 and goes to C1 and to AVCC, the chip's second supply pin, which
powers its analog parts and its pins PC0 to PC3 [9], the trigger pin among them. The current of this
second wire does not go through R1.

Most of our drawings leave out R5, C2 to C7 and T.+3.3V for simplicity, but the kit has them all.

R5 and R1 cut the red wire into three pieces. Each piece has several names on the board and on this
page. All the names in one row mean the same piece of metal:

| Piece | Its names | Its voltage |
|---|---|---|
| Before R5 | JP4's pin 2, marked 3V3, and the T.+3.3V test point | What the serial adapter gives |
| Between R5 and R1 | R1's supply end, JP2's pin 1, AVCC | A little lower, and the capacitors keep it almost constant |
| After R1 | The chip's end of R1, T.VCC, JP2's pin 2, the chip's VCC pin | A little lower again, and it moves with the chip's current: we measure here |
| The black wire, the way back | GND, JP4's pin 1, JP2's pins 5 and 6 | 0 V |

JP2, a group of six pins next to R1, is not in the drawing above: "Build the board" shows it.

C1 to C7 are tanks of charge ("The capacitor"). The bigger the tank, the less its voltage moves. C6
and C7, 220 µF each [1], are the big ones, called bulk capacitors. They are electrolytic capacitors,
which store much more charge than small ceramic ones. The two legs of an electrolytic are not the
same: the one marked "−" goes to GND.

Each burst of the chip's current comes out of the tanks between R5 and R1, goes through R1 and shows
at T.VCC as a dip. Then the supply slowly fills the tanks again, through R5. A capacitor between R1
and the chip would give the bursts itself, and the shunt would see only their average, so the board
has none there.

R5 and C6 also make a filter, which holds back the fast wiggles that come in with the supply: each
one is over before C6's voltage can follow it. C6 needs about a hundredth of a second to follow a
change. A change of the supply that lasts much longer gets through, and the shorter it is, the less
of it gets through.

A probe that measures against GND has a drawback: when the whole supply moves, both ends of R1 move
with it, and the probe sees that too. Here the capacitors keep R1's supply end almost constant, so
what moves T.VCC is mostly the chip. "Along the supply" shows it on our board.

<details>
<summary>NewAE's schematic, the whole board drawn with symbols. The lessons do not need it.</summary>

This is the whole board [1]:

![The Notduino's schematic](stuff/cw304_schematic.png)

To read it:

- A green line is a wire. A dot joins the lines that meet there, and lines that cross with no dot do
  not touch.
- A zigzag is a resistor: 51R is 51 Ω, and 10k is 10,000 Ω. R1, the shunt, is just above JP2.
- Two short bars are a ceramic capacitor: 100n is 100 nF, and 1u is 1 µF. A straight bar over a
  curved one, with a plus, is an electrolytic capacitor.
- A triangle against a bar, with two small arrows, is an LED.
- Every triangle marked GND is joined to the board's GND.
- Lines with the same name are joined too. VTARG is the board's supply before R5, and JP6 calls it
  VTG. On JP4, TIO1 and TIO2 are the pins printed RXD and TXD on the board.
- DNM, do not mount, marks three parts that the kit does not bring: Q1, the crystal, and C8 and C9,
  its two capacitors. "Build the board" adds them.
- IC1, the chip, has the name of its family. The kit's is an ATmega328P, which shares its data sheet
  with the others [9].

A copy of the schematic is in [stuff/](stuff/), under the Apache License 2.0.

</details>

### The shunt's size

Leave the kit's 51 Ω shunt in for the lessons. Each milliampere through it makes 51 mV across it. A
smaller shunt makes less, and the probe, with no amplifier, needs all the signal it can get: on
another of our boards, spa.py mostly needed fewer captures through the 10X probe with 51 Ω than with
10 Ω ("More captures through the 10X probe").

The shunt takes that voltage away from the chip's supply. Our serial adapter is set to 3.3 V, and
T.VCC was 3.07 V on a multimeter (3.08 V on the oscilloscope in DC): R5 and R1, 51 Ω each, take the
rest. On another of our boards R5 took 0.14 V and R1 took 0.13 V. Each jump of the chip's current
pulls T.VCC down a little more, for a moment.

Our 3.07 V is enough: at 8 MHz the chip needs 2.4 V. The faster the clock, the more voltage the chip
needs. The data sheet has the values for 4, 10 and 20 MHz, and between them the voltage rises evenly
[9]. That gives the values for 8 MHz and 16 MHz:

| Clock | Lowest supply |
|---|---|
| Up to 4 MHz | 1.8 V |
| 8 MHz, the lessons | 2.4 V |
| 10 MHz | 2.7 V |
| 16 MHz | 3.8 V |
| 20 MHz | 4.5 V |

Below the lowest supply, the data sheet promises nothing.

The chip also resets itself when its supply falls below a level between 2.5 V and 2.9 V, which
depends on the chip [9]: the fuses, settings that "A new chip" writes into the chip, turn that on.
So keep T.VCC at 3.0 V or more: "The probes" says how to check it. A larger shunt lowers T.VCC, and
so does more current through R5, from a faster clock or from an LED on one of the chip's pins.

A smaller shunt leaves the chip more of its supply. Our pickup, which comes after the lessons, did
well on 10 Ω, with its amplifier and without it ("The pickup with no amplifier"): the 10X probe
divides the signal by 10, and the pickup does not.

### Build the board

Open NewAE's guide next to this page, at its part ["Kit
Assembly"](https://chipwhisperer.readthedocs.io/en/latest/Targets/CW304%20Notduino%20Target.html#kit-assembly)
[1]. It has a photo of the parts with their names, and a video of the work. The first photo of that
page, at its top, shows the finished board from above: copy from it where each part goes. It does
not show the flat edge of the LEDs or the marked leg of C6 and C7 well: the table of parts below
says which way round they go. Your board will differ in three things. It has no jumper on JP2 or
JP8, it has metal loops in T.VCC and T.TRIG, and it has the parts that the kit lacks, at Q1, C8, C9
and JP6.

If you have never soldered, read ["Soldering is
Easy"](https://mightyohm.com/files/soldercomic/FullSolderComic_EN.pdf) first, a free comic of eight
pages. Then practice on something cheap, with the rules and the steps below. The 200 °C in the comic
is where solder melts. If you can set your iron's temperature, set it higher: 370 °C for solder with
lead and 400 °C for lead-free solder, as [Adafruit's
guide](https://learn.adafruit.com/adafruit-guide-excellent-soldering/preparation) says.

Put your safety glasses on before you start: solder can spit, and a leg flies off when you cut it.
The iron's tip burns at a touch: hold the iron by its handle, put it back in its stand each time you
let go of it, and unplug it when you finish. Work where the air moves, and keep the iron away from
anything that burns. Wash your hands when you finish: some solder has lead in it, which is
poisonous.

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

A good joint looks like the first one in this drawing. The solder covers the whole pad and surrounds
the leg, in a small cone:

![Three solder joints from the side: a good one, a ball that misses the pad, and solder that joins two legs](docs/img/concept_joints.png)

If you can still see part of the pad or of the hole, or the solder is a ball on the leg, heat the
leg and the pad again, together, and add a little solder. If the solder reaches another pad, lay the
end of the desoldering braid on it and press the iron's tip on the braid. Hold the braid by the reel
it comes on: the copper gets very hot. When the braid has soaked up the solder, lift the braid and
the iron together, or the braid sticks to the pad.

The resistors look alike, so sort them before you solder. The table below has the colored bands of
each value [1], and the board has the value printed at each place: 51R, 330R or 10k. Measure each
resistor too. Set the multimeter to ohms: the black lead goes in the socket marked COM, and the red
one in the socket for volts and ohms. If the dial has several ohms ranges, pick the smallest one
that is above the value. Then touch the resistor's two legs with the tips of the two leads, one on
each: the screen shows about its value. On a range marked k, the screen counts in thousands of ohms:
330 Ω shows as 0.330. One resistor of each value is left over, as a spare [1].

Solder the lowest parts first [1], in the order of the rows below. When the board is turned over, a
tall part keeps it off the table, and a low one can then drop out of its holes. The legs of the
socket and of the headers are too short to bend: hold each one in with a piece of tape while you
turn the board over. The names in the first column are printed on the board:

| On the board | Part | How to know it | Which way round |
|---|---|---|---|
| R1, R2, R3, R5 | 51 Ω resistor | Bands green, brown, black, gold, brown | Either way |
| R6, R7 | 330 Ω resistor | Bands orange, orange, black, black, brown | Either way |
| R4 | 10 kΩ (10,000 Ω) resistor | Bands brown, black, black, red, brown | Either way |
| IC1 | The 28-pin socket, with no chip in it yet | | Its notch on the notch printed at one end of IC1's outline |
| C1 to C5 | 100 nF ceramic capacitor | Marked 104 | Either way |
| C8, C9 | 22 pF ceramic capacitor | Not in the kit. They can look like the 100 nF ones: keep them apart | Either way |
| S1, S2 | Push buttons, both the same | USR is printed next to S1, and RST next to S2 | As their legs fit the holes |
| Q1 | 8 MHz crystal | Not in the kit. A metal can, marked 8.000 on ours | Either way |
| JP2, JP3, JP4, and JP8 with JP9 | Pin headers | 2 x 3, 1 x 7, 1 x 5 and 2 x 2 pins | The long pins up |
| JP6 | Six-pin shrouded header | Not in the kit | Its notch toward the USR button, S1 |
| JP1 | 20-pin shrouded header | The long box | Its notch on the mark printed on the board [1] |
| X1, X2 | SMA connectors | Gold-colored | Over the edge of the board, the middle leg on the side with the parts' names |
| LED1, LED2 | Red LED, green LED | The rim of each has a flat edge | That edge on the flat mark printed on the board [1] |
| C6, C7 | 220 µF electrolytic capacitor | A black can. The stripe down its side marks the negative leg | That leg in the hole with the "−" mark, a short bar printed next to it. The negative legs of the two face each other [1] |

The kit's 100 nF capacitors go at C3 to C5 too, although the schematic marks those three as 1u. X1
and X2, which the lessons do not use, have no holes: slide each one onto the edge of the board, and
solder its legs to the pads on both sides. Its metal body takes heat away from the joints, so each
outer leg needs the iron for a few seconds, and the body gets too hot to hold.

Only the chip plugs in, later, into its socket: solder all the other parts straight into the board.

The USBasp plugs into JP6 later. The six-pin plug of our USBasp's adapter has a key that fits the
header's notch, so it goes in only one way. With plain pins there, it would fit either way round. If
your plug has no key, turn it so that the mark of its pin 1 is on the side of the notch.

Then solder loops into three test points, for the probes' hooks and clips to hold: T.VCC, T.TRIG and
the GND point next to the RST button. NewAE's guide says the test points "can be made using a
cut-off resistor lead" [1]. Bend a cut leg into a small loop that stands up from the board, with
room under it for the probe's hook, and solder it into the hole, both its ends if they fit. The GND
point has two holes, one for each end of the wire. At T.VCC and T.TRIG ours are ready-made test
points, a metal loop on a white plastic base, and at that GND point a loop of bare wire:

![The shrouded header on JP6, its notch toward the USR button, and the loops at T.TRIG, T.VCC and GND](docs/img/plain_icsp.jpg)

The shrouded header on JP6, with its notch (outlined in white) toward the USR button, and our three
loops: T.TRIG and T.VCC on their white bases, and the GND point next to RST. Our board also has
loops at T.+3.3V and at a second GND point, next to X1, which the lessons do not use.

Put no jumper on JP2, JP8 or JP9: the lessons need none. NewAE's guide says to remove the jumpers of
JP8 and JP9 when a crystal is fitted [1]. Keep the kit's two jumpers for later. Never put a jumper
across JP2's pins 1 and 2, the row next to R1, while you measure: it joins the two ends of R1, and
then there is nothing to measure.

<details>
<summary>For later: what each position of JP2 does, and JP8 and JP9 for a ChipWhisperer</summary>

X1 and X2, the two SMA connectors, get the same signal: their centers are joined, and JP2's middle
row goes to both.

![JP2's positions and the two SMA connectors, drawn](docs/img/setup_jp2.png)

![JP8, JP9 and the crystal, drawn](docs/img/setup_clock.png)

</details>

Check the board before it gets power for the first time, with nothing plugged into it and the chip
still out of its socket.

1. Look at every joint in good light, and compare it with the drawing of the three joints. Each one
   must look like the good one, and no solder may join two pads. Look for a leg with no solder too:
   the next steps do not find one. Look at C6 and C7 again: an electrolytic the wrong way round
   fails, and it can burst. If you find one like that, take it out whole, as the end of "Take a part
   out" says, and turn it around.
2. Set the multimeter to ohms again, on the 200 Ω range if yours has ranges. Touch the two tips
   together: close to 0 Ω is what a short circuit reads. Hold them apart: what the screen shows now
   means that nothing joins them.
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

Now put the chip in. The legs of a new chip can stand wider than the socket [9]. If yours do, hold
the chip on its side, with one row of legs flat on the table, and tip its body gently until it
stands upright. Do the same with the other row: both must point straight down. Set the chip on the
socket with its notch at the same end as the printed notch, see that its 28 legs sit in their holes,
and push it down evenly. No leg may fold under it. If you must take it out, lift it a little at one
end with the tips of the tweezers, then at the other end, and so on: pulled up from one end only,
its legs bend.

The board gets power for the first time in "A new chip", from the USB port's 5 V through the USBasp,
with no protection against a short circuit, as the USBasp's Readme warns [15]. Before that, clear
the cut legs off the table, and from now on keep the board on something that does not conduct, such
as wood or cardboard: its joints stand out below, and a cut leg or a laptop's metal case under it
can join two of them.

### Take a part out

Skip this section until another one sends you here, to change R1 for example. Then unplug every
cable, take the probes off the board and put your safety glasses on. For a part with two legs:

1. Cut the part off with the side cutters, so that its two legs can come out one at a time. Cut
   close to the part: each leg must stand up from the board for the tweezers. You cannot use the
   part again: to keep it whole, do as the text below these steps says.
2. Stand the board on its edge against something heavy, so that you can use the iron on one side of
   it and the tweezers on the other. Hold the iron on the joint of one leg. When the solder melts,
   pull the leg out with the tweezers. Never pull before it melts: the copper ring around the hole
   can come off with it.
3. If the hole stays full, hold the desoldering braid by its reel, lay its end on the hole and press
   the iron on the braid until it soaks up the solder. Then lift the braid and the iron together.
4. Do the same with the other leg. Then solder the new part in, and look for solder that joins two
   pads.

If a part is flat on the board, as a crystal, an LED, C6 or C7 can be, the cutters do not reach its
legs. Leave out step 1, and in step 2 hold the part itself with the tweezers. When the solder melts,
lift that side of the part a little, and hold it there until the solder is hard. Do the same with
the other leg, and so on, until the part is out.

### If you use Linux or macOS

On Windows, go on to "What to install": we run our programs on Windows 11, and the steps below give
its commands. The programs are written for Linux and macOS too. On Linux (Ubuntu) we have run one of
them, cpa.py, on the captures of "No bench yet? Attack our captures". On macOS we have run none.

<details>
<summary>What changes on Linux and macOS</summary>

Follow the sections below, which explain each step and each new word, with these changes:

| | Windows | Linux | macOS |
|---|---|---|---|
| Python | from python.org | nothing to install: Ubuntu 24.04 and newer have it already | from python.org: the button gives an installer |
| avrdude | the x86 zip | `avrdude_v8.1_Linux_64bit.tar.gz`, for an Intel or AMD PC | its macOS build on an Intel Mac; `brew install avrdude`, with Homebrew (https://brew.sh/), on a Mac with an Apple chip |
| The window for the commands, and how it pastes | PowerShell, Ctrl+V | Terminal, Shift+Ctrl+V. On Ubuntu, Ctrl+Alt+T opens it | Terminal, Command+V. It is in Applications, Utilities |
| Lines only for Windows | `explorer .` and the `$env:PATH` line | leave them out | leave them out |
| Go into the folder of the ZIP | `cd ~\Downloads\rfsnitch-main\rfsnitch-main` | `cd ~/Downloads/rfsnitch-main` | `cd ~/Downloads/rfsnitch-main` |
| Check Python | `python --version` | `python3 --version` | `python3 --version` |
| Make the venv | `python -m venv venv` | `python3 -m venv venv` (Ubuntu needs `sudo apt install python3-venv` first) | `python3 -m venv venv` |
| Run Python after that | `venv\Scripts\python` | `venv/bin/python` | `venv/bin/python` |
| Permission to open the USBasp and the oscilloscope | the WinUSB driver, with Zadig | a udev rule for each | we have not tried it |
| Download a file | `curl.exe` | `curl` (Ubuntu needs `sudo apt install curl` first) | `curl` |
| Print that file's fingerprint | `certutil -hashfile optiboot_atmega328.hex SHA256` | `sha256sum optiboot_atmega328.hex` | `shasum -a 256 optiboot_atmega328.hex` |
| The serial port, for example | `COM5` | `/dev/ttyUSB0` | `/dev/cu.usbserial-XXXX` |
| Permission to open the serial port | nothing to do | your user in the dialout group ("Load the firmware") | we have not tried it |
| A folder in a command | `firmware\password` | `firmware/password` | `firmware/password` |

avrdude's files for Linux and macOS are on the same page as the Windows one ("What to install" has
the address). On Debian and Ubuntu, do not use `apt` for avrdude: it installs 7.1 or older, too old
for these steps. Unpack the file that you download. In every command, and also in those that avrdude
prints, type the full path of its `bin/avrdude` in place of `avrdude`. On Linux,
`tar xf ~/Downloads/avrdude_v8.1_Linux_64bit.tar.gz -C ~/Downloads` unpacks the file, and the path
is then `~/Downloads/avrdude_Linux_64bit/bin/avrdude`.

On Linux, a normal user can open the USBasp only with a udev rule, a file that tells Linux who may
open a device [15]. `avrdude -c usbasp/u` prints that rule and the commands that install it [16].
Over USB the oscilloscope needs a rule too ("Let Python reach the oscilloscope").

In place of Device Manager, `venv/bin/python -m serial.tools.list_ports` shows the serial ports. It
works after "Install the Python packages". Run it twice, first with the adapter unplugged and then
with it plugged in: the new name is your adapter's port.

</details>

### What to install

Type the commands below in PowerShell, a command window that comes with Windows. Do not use the one
that Git installs, Git Bash: it drops the backslashes of `venv\Scripts\python`. To open PowerShell,
type PowerShell in the Start menu and press Enter. After you install a program, open a new window:
one that was already open may not find it. In PowerShell, `cd` followed by a folder's name goes into
that folder, and `cd ..` goes back out.

Get these programs:

| Program | What it does here | Where to get it |
|---|---|---|
| Git | Downloads our programs | https://git-scm.com/ ("Get the code" says how to do without it) |
| Python 3.11 to 3.15; we use 3.14 | Runs our programs | https://www.python.org/downloads/ (on Windows, the button gives Python's install manager) |
| avrdude 8.1 [16] | Writes firmware and settings into the chip | On Windows, `avrdude-v8.1-windows-x86.zip` from https://github.com/avrdudes/avrdude/releases/tag/v8.1 (it runs on 64-bit Windows too) |
| Zadig [17], on Windows | Installs the USB driver of the USBasp ("A new chip") and of the oscilloscope ("Let Python reach the oscilloscope") | https://zadig.akeo.ie/ |
| The serial adapter's driver, on Windows, if it is missing | Makes the adapter show up as a port, such as COM5 | The maker of the adapter's chip. Ours has an FTDI chip: https://ftdichip.com/drivers/vcp-drivers/ [18] |

A driver is the program through which Windows talks to a device. To see if the adapter has its
driver, plug it into the PC with its wires joined to nothing. Right-click the Start button, choose
Device Manager and open Ports (COM & LPT): the adapter should be there. If that line or the adapter
is missing, install the driver from the maker of the adapter's chip. Then unplug the adapter.

Zadig needs no installation [17]: the file that you download is the program. Do not open it yet. Its
button changes the driver of a device, and "A new chip" says which one to pick.

avrdude has no installer. Right-click its zip, choose Extract All, type `C:\avrdude` as the folder
and press Extract. Then open PowerShell and type these two lines:

```
$env:PATH += ";C:\avrdude"
avrdude
```

The first line tells this PowerShell window which folder avrdude is in. The second prints avrdude's
options, and its last line gives the version, 8.1. Each new window needs the first line again before
you use avrdude in it. If PowerShell does not know `avrdude`, type the first line again, and check
with `dir C:\avrdude` that `avrdude.exe` is in that folder itself and in no folder inside it.

### Get the code

Open PowerShell and type these three lines:

```
git clone https://github.com/therealdreg/rfsnitch $HOME/rfsnitch
cd ~/rfsnitch
explorer .
```

The first line downloads our files into a new folder, `rfsnitch`, in your user folder: `C:\Users\`
and your user name, which PowerShell also calls `$HOME` and `~`. The second goes into the new
folder. The third opens it in a window: you should see `requirements.txt` and `spa.py`, or
`requirements` and `spa` when Windows hides the ends of the names. This is the `rfsnitch` folder,
and every step below starts in it. A new PowerShell window opens in another folder, so type
`cd ~/rfsnitch` in it first. Inside the `rfsnitch` folder there is one more with the same name,
which holds the programs' code: no step below starts there.

Without Git, press the Code button on the GitHub page, then Download ZIP. In your Downloads folder,
right-click the file, choose Extract All and press Extract. Windows puts the folder inside another
one with the same name, so in PowerShell go into both, here and in each new window:

```
cd ~\Downloads\rfsnitch-main\rfsnitch-main
```

That inner `rfsnitch-main` is then your `rfsnitch` folder.

### Install the Python packages

Check Python first: `python --version` must print 3.11 to 3.15. The first time, Python's install
manager may fetch Python itself before it answers. If it asks questions, press Enter at each. If the
version is older, or Windows answers "Python was not found", use `py` in place of `python`:
`py --version`, and `py -m venv venv` as the first line below. Then:

```
python -m venv venv
venv\Scripts\python -m pip install -r requirements.txt
```

A venv is a folder with its own Python and packages, so this project changes nothing in your main
Python. pip, Python's package installer, ends with `Successfully installed` and the names of the
packages; a notice about a newer pip does no harm. From here on, every Python command starts with
`venv\Scripts\python`, the Python in that venv.

### A new chip

Do this section once, with the USBasp [15]. It is a programmer, a small device that writes into a
chip from the PC. It goes on JP6, the board's six-pin ISP header. ISP means in-system programming:
the chip stays on its board. The USBasp writes two things into the chip:

- The bootloader, a small program that stays in the chip and loads new firmware through the serial
  port. Ours is called optiboot. From then on the firmware goes in through the serial adapter ("Load
  the firmware").
- The fuses, a few settings that the chip keeps apart from its program. A new ATmega328P runs on a
  slow clock of its own, at 1 MHz. The fuses make it run from the 8 MHz crystal.

A chip sold with a bootloader already in it goes through the same steps, as the one on the lessons'
board did.

The USBasp also powers the board through JP6, at 5 V in its original design [15]. That is too much
for some of the things you may have on the board, so in this section only the USBasp is on it. The
two devices that write into the chip never share the board:

| | The USBasp | The serial adapter |
|---|---|---|
| Goes to | JP6 | JP4 |
| Gives the board | 5 V | 3.3 V |
| Writes | the fuses and the bootloader | the firmware |
| When | once | each time you change the firmware |

Follow this order, with the USBasp and the serial adapter unplugged from the PC. The drawing shows
the end of step 5, and its numbers are those of the steps. Its top right corner shows how the
USBasp's plug goes into JP6:

![The USBasp on JP6, and nothing else on the board](docs/img/setup_isp.png)

1. If the serial adapter's wires are on JP4, take them off: the USBasp's 5 V would reach the
   adapter.
2. Leave JP1, the board's 20-pin connector, empty: NewAE warns that 5 V on the board destroys a
   ChipWhisperer-Lite plugged in there [1].
3. On the USBasp, close the jumper that powers the board: its Readme calls it J1, Power target [15].
   If yours has a jumper for 3.3 V and 5 V in its place, set that one to 5 V: by its Readme, the
   original USBasp programs only 5 V boards [15].
4. Join the USBasp's 10-pin cable to the small adapter with 6 pins. Push the adapter's plug into
   JP6: its key, the small bump on one side, goes in the notch, toward the USR button, S1. If yours
   has no key, "Build the board" says how to turn it.
5. Put your safety glasses on and keep your face away from C6 and C7: one that is the wrong way
   round can burst. Then plug the USBasp into the PC. The board's red LED, marked PWR, lights. If a
   part gets hot or smells, or the LED stays dark, unplug the USBasp at once. Before you plug it in
   again, check the jumper of step 3, the plug on JP6, the joints, and which way round the LED, C6,
   C7 and the chip are ("Build the board"). A C6 or C7 that had power the wrong way round is
   damaged: fit a new one ("Take a part out").

On Windows the USBasp needs a USB driver, WinUSB, and Zadig [17] installs it:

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
USBasp: changing its firmware needs a second programmer [15]. In the second screenshot the button's
small arrow is open. You do not need its other choices.

![Zadig's Options menu](docs/img/zadig_list_all.png)

![Zadig with the USBasp](docs/img/zadig_usbasp.png)

The bootloader is `optiboot_atmega328.hex`, a file from the code that Arduino publishes for these
chips [19]. A .hex file holds a program for the chip, written as text. In PowerShell, in the
`rfsnitch` folder, this line downloads it there:

```
curl.exe -L -o optiboot_atmega328.hex https://raw.githubusercontent.com/arduino/ArduinoCore-avr/1.8.8/bootloaders/optiboot/optiboot_atmega328.hex
```

Then check that it arrived whole. This line prints its SHA-256, a fingerprint of the file's bytes:

```
certutil -hashfile optiboot_atmega328.hex SHA256
```

It must read `3fe5f1e25110ba20ca8ec7b520c1146417bcf864c80ebd960edeb16efa5b9a61`. If it differs,
download the file again.

This optiboot is built for a chip at 16 MHz, where it talks at 115200 baud (bits a second). Our chip
runs at 8 MHz, half of that, so it talks at half the speed, about 57600 baud. The avrdude commands
of "Load the firmware" use that speed.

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
defaults: lfuse 0x62, hfuse 0xD9 and efuse 0xFF [9]. The chip on the lessons' board was sold with a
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
  calls it J3 and asks for it when the chip's clock is under 1.5 MHz [15], and a new chip's is
  1 MHz. The line still shows then, and does no harm. If your USBasp has no such jumper, go on if
  the four values came out: ours wrote six new chips with its slow clock off.
- `Error: cannot find USB device with vid=0x16c0 pid=0x5dc`: the PC does not reach the USBasp. Check
  its USB plug, then its driver in Zadig or, on Linux, the udev rule of "If you use Linux or macOS".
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
no clock: it runs nothing, and the USBasp cannot reach it until a crystal is in place.

By our calculation each write also takes the chip a little past two limits of its data sheet, for a
few milliseconds. The chips that we wrote this way worked afterwards, and those of our first two
boards ran both attacks, so go on.

<details>
<summary>The numbers, and a jumper that would avoid it</summary>

The USBasp's pins go up to 5 V. The chip gets its supply through R5 and the shunt, so its VCC falls
when it takes more current, and during a write it takes about 7.5 mA, by the data sheet's typical
plot [9]. We calculate that on the kit VCC is then about 0.6 V below those pins, where the limit is
0.5 V, and about 0.4 V below AVCC, where the limit is 0.3 V.

A jumper on JP2's pins 1 and 2, the row next to R1, would join the shunt's two ends. VCC would then
be about 0.2 V below those pins, inside both limits. That is a calculation too: we have not tried
it. If you do, unplug the USBasp first, put the jumper on and plug the USBasp back in. After the
write, unplug the USBasp and take the jumper off: with it on, there is nothing to measure.

</details>

The command, and what our run printed:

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

It worked if your run prints `502 bytes of flash verified` too. If avrdude says that the file
`is not readable`, this window is not in the `rfsnitch` folder: go into it, as "Get the code" says,
and type the command again. For any other error, see the list above.

lfuse 0xFF runs the chip from the crystal, hfuse 0xDE starts it in the bootloader, and efuse 0xFD
turns on the reset at low voltage of "The shunt's size" [9].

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
   about 3.3 V. If it does not, unplug the adapter, put its jumper on 3V3, plug it in and read
   again.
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

Through its DTR pin the adapter restarts the chip when the PC asks for it. Look for a pin marked DTR
or DTR#: makers print it either way. Join it straight to RST, JP4 pin 5, with a jumper wire and no
capacitor. RST goes to the chip's reset pin.

On our adapter that pin is inside the case, under the window in its top. The DTR wire is the white
one that comes out of the window in the photo below. The cable's own white wire is CTS.

![Where the DTR wire comes from](docs/img/plain_dtr.jpg)

The header under the window has seven pairs of pins. Count them from the USB plug, on the left in
the photo below. The first four pairs pick the voltage, and the jumper is on the third, 3V3. The DTR
wire is on the sixth pair, on the front pin of the two, the one nearer the middle of the adapter's
board. The pin's name, DTR#, is printed on the back of that board.

![The DTR wire seen from the side](docs/img/plain_dtr_side.jpg)

**With DTR wired straight, do not press the board's RST button while the adapter is plugged in.**
The button would join the adapter's DTR pin to GND, and while the chip runs, that pin is at 3.3 V: a
short circuit.

While DTR is on, the straight wire holds the chip in reset: the chip runs nothing and answers
nothing. When DTR goes off, the chip starts again, first its bootloader and then the firmware.
avrdude 8.1, spa.py and cpa.py turn DTR on and off to restart the chip, so the straight wire is all
they need. Versions of avrdude before 7.2 keep DTR on while they work, and then the chip never
answers.

If your wire or your board already has a 100 nF capacitor between DTR and RST, it works too. It lets
only DTR's changes through, so the chip restarts once each time DTR turns on.

Now all five wires are on. Check again that GND is on pin 1 and VCC on pin 2: the other way round,
they can damage C6, C7 and the chip. Then plug the adapter into the PC: the board's red LED, marked
PWR, lights. If it stays dark, unplug the adapter and check the GND and VCC wires.

### Load the firmware

Now load the firmware that the SPA lesson attacks. It asks for a password over the serial port and
answers `OK` or `FAIL`, and its password is `dr3gcl4`. The file is ready in
[firmware/password/](firmware/password/): `password_8mhz.hex`, for a chip at 3.3 V with an 8 MHz
crystal, like ours. The CPA lesson uses another firmware, and you load it the same way when you get
there ("Load the AES firmware").

(The other .hex file there, `password_16mhz.hex`, is for a 5 V board at 16 MHz, such as an Arduino
UNO R3. That is a small ready-made board with the same chip, and it needs a shunt added: "At 16 MHz
and 5 V, as on an Arduino UNO". Both files also hold AVR-LibC's start-up and watchdog code, under
its own license: [firmware/AVR-LibC-LICENSE.txt](firmware/AVR-LibC-LICENSE.txt).)

avrdude [16] sends the file through the serial adapter to optiboot, the bootloader of "A new chip".
It needs the name of your adapter's port:

- On Windows, open Device Manager, Ports (COM & LPT). Unplug the adapter, then plug it in again. The
  line that goes away and comes back is yours, for example COM5. If none does, install the adapter's
  driver ("What to install"), with its wires still on JP4, and plug the adapter in again.
- On Linux and macOS, "If you use Linux or macOS" says how to find the port, and how to write the
  folders of the command below. On Linux, to be allowed to open the port, also add your user to the
  dialout group with `sudo usermod -aG dialout $USER` (on Arch Linux that group is `uucp`), then log
  out and in again.

Type this in the `rfsnitch` folder, with your port in place of COM5:

```
avrdude -c arduino -P COM5 -b 57600 -p m328p -D -U flash:w:firmware\password\password_8mhz.hex:i
```

Our run ended like this:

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

That is all for this step: go on to "Check the chip". The folded parts below are for special cases,
and a click opens each.

<details>
<summary>Only if your board is an Arduino UNO: the command for it.</summary>

An Arduino UNO comes with optiboot, at twice the speed, and
`avrdude -c arduino -P COM5 -b 115200 -p m328p -D -U flash:w:firmware\password\password_16mhz.hex:i`
loads the firmware there.

</details>

<details>
<summary>Only if your chip has no bootloader: load the firmware with the USBasp.</summary>

**The command below writes the chip's fuses and erases the whole flash, a bootloader too.** If your
chip has a bootloader, the serial adapter can no longer load firmware after it. With lfuse 0xFF the
chip runs from its crystal, so the crystal must be on the board. If it is not, unplug the board from
the PC before you solder it in. With hfuse 0xD9 the chip starts at the firmware, with no bootloader.

Unplug the serial adapter from the PC. Then connect the USBasp [15], or another ISP programmer, with
the steps of "A new chip": the adapter's wires off JP4 first, the 20-pin connector empty, and the
board powered at 5 V from the USBasp. Its Readme says that it can program only 5 V boards, unless
you add a level converter. Once the command below has worked, unplug the USBasp from the PC and take
it off the board. Then put the serial adapter's wires back and plug the adapter in. This way also
loads the firmware with no serial adapter, but spa.py and cpa.py need one to talk to the chip. From
the `rfsnitch` folder:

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

To build the .hex files yourself, you need avr-gcc 8 or newer and AVR-LibC [20]. On Ubuntu 26.04,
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

Now talk to the chip. You need a serial terminal, a program that shows what the chip sends and sends
what you type. miniterm is one, and it came with the Python packages. The firmware talks at 38400
baud (57600 was the bootloader's speed). With the adapter plugged in, type this in the `rfsnitch`
folder, with your port in place of COM5:

```
venv\Scripts\python -m serial.tools.miniterm --dtr 0 COM5 38400
```

1. miniterm prints a few lines that start with `---`. On Windows usually nothing else shows, and
   that is normal: the chip is waiting for you. Sometimes the chip restarts when the port opens, and
   then `password` and `pw: ` show about 2 s later.
2. Wait 2 s. If the chip did restart, its bootloader reads what you type until then.
3. Type `dr3gcl4` and press Enter. Nothing shows while you type. The chip answers `OK`, and then
   `pw: `, which asks for the next password. If it answers `FAIL`, type the password again.
4. Type any other word and press Enter: it answers `FAIL`.
5. Close miniterm with Ctrl+], or close its window. Do it before you run avrdude, spa.py or cpa.py:
   on Windows only one program at a time can open a serial port. On Linux and macOS, spa.py and
   cpa.py stop with an error while miniterm has the port, but avrdude opens it too, and then each
   may get only part of what the chip sends.

`--dtr 0` keeps DTR off. Without it, miniterm turns DTR on when it opens the port. With DTR wired
straight to RST, as ours is, the chip then stays in reset and answers nothing until you close
miniterm. With a 100 nF capacitor in the DTR wire, leave `--dtr 0` out: the chip restarts each time
the port opens, so wait about 2 s for `password` and `pw: ` before you type.

If the chip does not answer the password, check four things: that you typed `--dtr 0`, that the port
is the adapter's, that TXD and RXD cross, and that you loaded the file for your crystal. To move a
wire, close miniterm, unplug the adapter, move the wire, plug the adapter back in and try again. If
miniterm says `could not open port`, the port has another name, or another program is using it.

If you loaded the firmware with the USBasp, check the straight DTR wire too: a load through the
serial adapter has already used it. Open miniterm without `--dtr 0` and type a password: the chip
must stay silent, held in reset. If it answers, the wire is on another pin or makes no contact.
Close miniterm, open it again with `--dtr 0`, wait 2 s and type the password again: now the chip
must answer. Then close miniterm.

In another serial terminal, set 38400 baud and 8N1: 8 data bits, no parity bit and 1 stop bit. With
DTR wired straight, turn DTR off there too.

### The front panel

This is the front of our oscilloscope. The numbers mark the parts that the next sections use, and
the list names them. The button with the power symbol, at the lower left, switches the oscilloscope
on. We covered the screen, and the cables are from another measurement.

![The front of the oscilloscope, with numbers on the parts that the next sections use](docs/img/front_panel.jpg)

1. The button marked 1 opens channel 1's menu. The big knob above it sets the volts per division,
   and the small one below it moves the trace up and down.
2. The buttons under the screen: each one picks the menu entry above it.
3. The Intensity/Adjust knob: turn it to choose, and push it to accept.
4. Measure shows a value of the trace, such as its average. Utility opens the general settings: IO
   Set, for the USB and LAN ports, is one of them.
5. The trigger buttons: Setup, Auto, Normal and Single. The Level knob is below them.
6. Auto Setup, the blue button, finds a signal and draws it.
7. The big Horizontal knob sets the time per division.
8. The inputs: 1, 2 and EXT. The lessons use 1 and EXT.
9. The probe compensation output gives a test signal. The contact below it is ground.

### Let Python reach the oscilloscope

These steps are for USB on Windows, where the oscilloscope needs the WinUSB driver, as the USBasp
did. "On Linux" and "Over the LAN" come after them.

1. Switch the oscilloscope on, and connect the USB port at its back to the PC with its USB cable.
2. Open Zadig [17], choose Options, List All Devices, and pick the oscilloscope in the list. Ours
   shows up as SDS1202X-E. The first number of its USB ID, the maker's, must be F4ED or F4EC, the
   two that spa.py and cpa.py look for: ours reads F4ED EE3A.
3. **If that number is anything else, you have picked another device, such as the keyboard or the
   serial adapter: do not click the button.** WinUSB would replace that device's driver, and the
   device would stop working until you put its driver back in Device Manager.
4. Set the box to the right of the green arrow to WinUSB, and click the big button, as for the
   USBasp ("A new chip").

   ![Zadig with the oscilloscope](docs/img/zadig_siglent.png)

5. In the `rfsnitch` folder, run `venv\Scripts\python findscope.py`. Its last line says which
   oscilloscope it found, and how. Ours read:

   ```
   scope: Siglent Technologies SDS1202X-E over USB (USB0::62701::60986::<serial number>::0::INSTR)
   ```

   62701 and 60986 are the USB ID again: F4ED and EE3A are the same numbers in hexadecimal. When
   findscope.py finds no oscilloscope, its message ends with what to check.
6. On the oscilloscope, press Setup among the trigger buttons. In the menu along the bottom of the
   screen, Coupling must be at DC and Noise Reject at Off, as in the picture of "The screen after a
   run". If one is not, press the button below its name until it is [12]. spa.py and cpa.py make the
   other settings that the lessons need, but not these two.

If the oscilloscope is not in Zadig's list, press Utility on it, then IO Set, then USB Device, and
set that port to USBTMC [12].

You do not need NI-VISA, National Instruments' software for instruments. If you have it for other
work, WinUSB takes the place of its driver for this oscilloscope. Programs that reach the
oscilloscope over USB through NI-VISA stop finding it until you put that driver back.

#### On Linux

Do steps 1, 5 and 6, on macOS too: Zadig is only for Windows. In step 5, run
`venv/bin/python findscope.py`. As with the USBasp, a normal user can open the oscilloscope over USB
only with a udev rule ("If you use Linux or macOS"). When it is missing, findscope.py, spa.py and
cpa.py print it and say where to put it. spa.py and cpa.py also tell you when your user has to join
the dialout group for the serial port ("Load the firmware").

#### Over the LAN

The LAN needs no driver, so it also serves a PC with Windows on ARM. There pip may leave out libusb,
the USB library that our programs use, and over USB they then say `No backend available`. We have
not tried such a PC. The steps below take the place of steps 1 to 5 above. After them, do step 6.

1. Switch the oscilloscope on, and plug its LAN port into the router the PC is on. Use a router of
   your own, never a shared network such as a school's: the oscilloscope asks for no password, so
   anyone on that network can change its settings.
2. On the oscilloscope, press Utility, then IO Set, then IP Set. Turn DHCP on, so that the router
   gives it an address, press Save, and read the address [12].
3. In the `rfsnitch` folder, run `venv\Scripts\python findscope.py --lan 192.168.1.50`, with your
   address in place of 192.168.1.50. Its last line must say `over the LAN`. spa.py and cpa.py need
   the address too: add `--scope 192.168.1.50` to each of their commands. Or type it once in each
   new window, before the commands: `$env:RFSNITCH_SCOPE_LAN = "192.168.1.50"` in PowerShell,
   `export RFSNITCH_SCOPE_LAN=192.168.1.50` on Linux and macOS.
4. If the oscilloscope does not answer at that address, switch it off and on with its LAN cable in.

### <a id="compensate-a-new-probe"></a>First steps with the oscilloscope

Do this once, before the probes go on the board. Unplug the serial adapter from the PC and put the
board aside. You see a first signal and learn the two scales of the screen. Then you compensate one
probe: you tune it to your oscilloscope, so that it shows fast changes at their right size. Take the
probe that will stay on channel 1, and find these parts on it:

![The parts of a probe, its hook on a test point, and the test signal in three shapes](docs/img/concept_probe_parts.png)

The end of the probe is a plastic cover with a small hook inside. When you slide the cover, the hook
comes out. Put the hook around the metal that you measure and let the cover go: the hook grips. The
bare tip is under the cover. If you do not see the screw, turn the probe over, and look at its plug
too.

1. Switch the oscilloscope on. Set the probe's switch to 10X and plug the probe into channel 1.
2. At the bottom right of the oscilloscope's front are two small metal contacts, number 9 in "The
   front panel". The upper one, the probe compensation output, gives a test signal, a voltage that
   jumps up and down 1,000 times a second. The lower one is ground. Put the probe's ground clip on
   the lower one, then its hook on the upper one.
3. Press the blue Auto Setup button. The oscilloscope finds the signal and draws it: a square wave,
   which jumps between two levels. If no wave shows, check that the hook and the clip hold the
   metal, and press the button again.
4. Turn channel 1's scale, the big knob above the button marked 1. The wave gets taller or flatter,
   and the volts per division change at the right of the screen. Turn the time scale, the big knob
   under the word Horizontal. The wave gets wider or narrower, and the time per division changes at
   the top of the screen. The signal itself stays the same. You cannot spoil anything here: spa.py
   and cpa.py set both scales themselves. If the screen splits in two, you have pushed the
   Horizontal knob: push it again.
5. Press Auto among the trigger buttons, and turn the Level knob below them. It sets the voltage at
   which the trigger comes, and a line on the screen shows it while you turn. While the line is
   between the bottom and the top of the wave, the picture stands still: the wave rises through the
   line, and the oscilloscope draws each new picture with that moment at the same place. Above the
   top, the wave never reaches the line, and the picture does not stand still.
6. Press Auto Setup again, and compare the corners of the wave with those of the drawing. If they
   are rounded, or have a peak, turn the screw in the small hole on the probe with a plastic
   screwdriver until they are square [12]. If they get worse, turn it the other way.
7. Auto Setup sets up the trigger too, so check its Coupling and Noise Reject once more, as in step
   6 of "Let Python reach the oscilloscope".
8. Take the hook off first, then the ground clip. Leave the probe in channel 1, and keep it away
   from the board until "The probes".

The three buttons below Setup say when the oscilloscope draws. Auto draws all the time, with a
trigger or without one. Normal draws only when a trigger comes, and keeps the last picture until the
next one. Single waits for one trigger, draws it and stops [12].

### The probes

The photo at the start of "Set up the bench" shows the probes on. The drawing shows the same board
the same way round, with the same numbers.

![Where each probe and wire goes, drawn](docs/img/setup_standard.png)

Follow these steps. The board stays off until step 7:

1. Unplug the serial adapter from the PC ("Good habits").
2. The first probe goes into channel 1, with its switch at 10X and no 50 Ω terminator there. If you
   have not compensated it yet, do that first, as "First steps with the oscilloscope" says.
3. Put its ground clip on the GND test point next to the RST button, and on no other point ("The
   oscilloscope's ground" says why). Keep the clip's lead close to the probe: a lead that hangs in
   an arc picks up more radio.
4. Hook its tip on the loop of T.VCC, the test point at the chip's end of R1. Hook it low, as close
   to the board as it goes (on ours, next to the loop's white base), as in the photo.
5. Switch the second probe to 1X and plug it into the EXT input. Put its ground clip on the same GND
   test point, and hook its tip on the loop of T.TRIG. If your board has no loop there, hook it on
   the pin marked 0 on JP3, next to T.TRIG: both are the chip's pin PC0.
6. Pull gently on each probe: its hook must hold the metal, as in the drawing of "First steps with
   the oscilloscope". Several times ours did not, and the chip's signal shrank, to about half its
   size at worst. Check it again each time you solder or move wires nearby. "Probe points and the
   trigger probe" says how a bad contact showed on our boards.
7. Plug the serial adapter back into the PC.
8. With the password firmware on the chip, check T.VCC with the multimeter on DC volts, its black
   lead on the GND test point and its red lead on T.VCC's loop. It should read between 3.0 V and
   3.3 V. Ours reads about 3.07 V. If it reads more than 3.3 V, the adapter is set to a higher
   voltage: unplug it, put its jumper back on 3V3 ("The serial adapter"), plug it back in and read
   again.

If T.VCC reads less than 3.0 V, the chip may reset itself: it does so when its supply drops below a
level between 2.5 V and 2.9 V. Try this, in order, with the multimeter back on DC volts each time
you read T.VCC:

1. Check that the adapter is set to 3.3 V. If it is not, unplug it, put its jumper on 3V3 and plug
   it back in.
2. Read T.VCC again with the multimeter, its leads on clean metal.
3. Unplug the serial adapter and take the probes off the board. Then measure R1 and R5 with the
   multimeter on ohms, its tips on the two joints of each. Once the reading is steady, both must
   read about 51 Ω, or R1 about 10 Ω if you changed it for the pickup. If one does not, one of its
   joints is bad, or it is a resistor of another value: heat the joint again and add a little
   solder, or take the resistor out as "Take a part out" says and solder one of the right value in
   its place. After the repair, put the probes back on, plug the adapter back into the PC and read
   T.VCC again.
4. If both are right and T.VCC is still low, take R5 out as "Take a part out" says, with the adapter
   unplugged, the probes off the board and your safety glasses on. Then solder a short wire into its
   two holes, see that its solder joins no other pad, put the probes back on, plug the adapter back
   into the PC and read T.VCC again.

Apart from the two trigger settings of "Let Python reach the oscilloscope", you set nothing on the
oscilloscope for the lessons. The commands of both lessons have the option `--probe`: with it,
spa.py and cpa.py put channel 1 in AC coupling, at 0.1 V a division. AC coupling puts a capacitor in
the oscilloscope's input: the steady 3.07 V stays out, and only the changes come through. (This is
channel 1's coupling. The trigger menu's Coupling stays at DC.) The programs also tell the
oscilloscope that the probe is at 10X, so that the screen shows the voltage at its tip.

They cannot move the switches on the probes, so check them yourself. Channel 1's probe stays at 10X:
at 1X ours, a Siglent PP215, passes only up to 6 MHz [21], less than the chip's 8 MHz clock, and
weakens the chip's fast changes. The trigger probe is at 1X, so that EXT sees the trigger pulse at
its full height, about 3 V. spa.py and cpa.py trigger at 0.15 V, far below that. A ground spring in
place of the clip, or a coax cable in place of the probe, picks up much less radio ("Less noise: a
ground spring or a coax cable").

The bench is ready. To see it work before you read the lesson, run the command of "Run the SPA
yourself" now: ours found the password in 140 s. Then come back and read the lesson, which explains
what you have just watched. If your run stops, "If spa.py does not find the password" says what to
check.

#### Read T.VCC on the oscilloscope

<details>
<summary>The multimeter is enough. This is how to see T.VCC on the screen too.</summary>

1. Press Auto among the trigger buttons. Now the screen runs although the chip sends no trigger
   while it waits.
2. Press the channel 1 button, and set Coupling to DC and Probe to 10X. At 1X, its default, the
   screen shows a tenth of the voltage.
3. Turn channel 1's scale to 1 V a division.
4. Press Measure, then Type. Turn the Intensity/Adjust knob to Mean, the average, and push it.

This reading can be one or two tenths of a volt off, and a probe with a poor contact can read low
("Setup problems we met"). spa.py and cpa.py put their own settings back when they start.

</details>

### Another day

The chip keeps its fuses and its firmware with the power off, and the PC keeps its drivers and the
Python packages. To start again:

1. With the serial adapter unplugged, put the probes on ("The probes"). Switch the oscilloscope on,
   then plug the adapter in.
2. Check with the multimeter that T.VCC reads between 3.0 V and 3.3 V.
3. Open PowerShell and go into the `rfsnitch` folder with `cd` ("Get the code"). If your
   oscilloscope is on the LAN, set `RFSNITCH_SCOPE_LAN` again ("Over the LAN").
4. To load firmware, type the `$env:PATH` line of "What to install" in that window first.
5. Run the attack. spa.py needs the password firmware on the chip, and cpa.py the AES firmware. With
   the other one, they stop and name the section that loads the right one.

## <a id="spa-a-password-from-the-power-trace"></a>Lesson 1, SPA: a password from the power trace

SPA, Simple Power Analysis, looks straight at the power a chip uses while it works [5]. Sometimes a
secret decides which steps the chip runs next. Then the power trace can show those steps, and with
them the secret.

In this lesson a chip checks a password, and we find the password one character at a time, without
knowing it. The check stops at the first wrong character, so each right character keeps the chip
busy a little longer, 1.25 µs on our chip, and the power trace shows it. In the drawing, each row is
one attempt, and the yellow box is the trigger pulse, just before the check. Each box after it is
one comparison, a round. Count the rounds in each row:

![Four attempts as rows of boxes: each right character adds one box](docs/img/concept_rounds.png)

The chip stops at the first "no", so the more characters are right, the longer the row.

The attack does this for each character:

1. It sends the chip each of the 36 candidates, `a` to `z` and `0` to `9`, and captures one or more
   traces of each. It does the same with an attempt that can never be right, the reference.
2. It cleans the captures: it lines them up, averages those of the same attempt and filters the
   average.
3. It compares each candidate with the reference. The wrong ones look like it, and the right one
   does not.
4. It keeps the right one and goes on to the next character: after `d` it tries `da` to `d9`. It
   stops when the chip answers `OK`.

We look first at what the chip does when it checks a password, and then at how to get captures clean
enough to see a difference of 1.25 µs.

### The password check

This is the part of the firmware that checks the password, written in the C language
([firmware/password/password.c](firmware/password/password.c)). You do not need to know C: the line
that starts with `while` and the one under it do the work, and the text below says what they do.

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

`n` counts the characters that match, and starts at 0. The `while` line compares one character of
the attempt with the one in the same place of the password. If they are the same, `n++` adds 1 to
`n`, and the `while` line compares the next two. At the first two that differ, it stops. Code that
repeats like this is a loop, and each time around is a round, one box of the drawing above.

In C, a byte of value 0 marks the end of a text. (The character `0` is a byte too, but its value is
48.) `sizeof(password)`, the size of the password in bytes, counts that zero too, so the loop also
checks that the attempt ends where the password does: only the whole password gets `OK`. That zero
is the "end" of the drawing. So the attempt `d` takes two rounds: its `d` is right, and then its end
is compared with the `r` of the password. The password is `dr3gcl4`, and the attack does not know
it. Its seven characters and the end make eight rounds.

Each right character adds one full round: six instructions, the steps of a program, which take 10
ticks of the clock, 1.25 µs at 8 MHz. So the time that the check takes tells how many characters are
right. All the times in this lesson are for our `password_8mhz.hex`, on a chip at 8 MHz.

<details>
<summary>Where the 10 ticks come from</summary>

| Instruction | Ticks |
|---|---|
| Load a character of the attempt from memory into a register | 2 |
| Load the one in the same place of the password into another register | 2 |
| Compare them and, if they are the same, skip the jump out of the loop | 2 |
| Add 1 to `n` (`subi r24, 0xFF` subtracts 255: in a byte, that is the same as adding 1) | 1 |
| Compare `n` with 8, the seven characters and the zero | 1 |
| Jump back to the start of the loop | 2 |

The ticks come from the data sheet's instruction set summary [9], and the instructions from the
firmware itself: `avr-objdump -D -m avr5 firmware/password/password_8mhz.hex` lists them;
avr-objdump comes with avr-gcc ("Load the firmware").

</details>

### A power trace

This is one capture through the 10X probe, as it came from the oscilloscope, while the chip checks a
wrong password, "0". The yellow band is the trigger pulse, and the check comes right after it:

![One capture of the attempt "0" through the probe, with the check marked, and four ticks close up](docs/img/probe_spa_1_one_capture.png)

The check is a small part of the capture: with a wrong first character it is over by about 3.5 µs.
Then the chip prepares its answer, FAIL, and starts to send it. The marks over the trace are ours:
the trace alone does not say which part is the check. The next sections show how to find it.

The trace swings around 0 V because channel 1's AC coupling keeps the steady 3 V of T.VCC out and
lets only its changes through ("The capacitor"). At each tick of its clock the chip takes a short
burst of current, and more current pulls T.VCC down. So each burst shows as a dip: the trace goes
down and comes back up. There is a deep dip at every tick, and a smaller one about half a tick
later. The lower panel shows four ticks close up, the average of 64 captures, so that the noise is
out of the way. Each black bar is one tick, 125 ns at 8 MHz.

In the upper panel, the two deepest dips, at 0 µs and 2.25 µs, come with the start and the end of
the trigger pulse, when the trigger pin switches, and have nothing to do with the check ("What the
probe sees" and "Along the supply" say how we know). From its lowest point to its highest, the trace
there spans 104 mV at the probe's tip, about one square of the screen at the lessons' 0.1 V a
division. The 10X probe divides that by 10, so the oscilloscope's input sees about 10 mV. The
average of 64 such captures has less noise. Over the time of the upper panel, and away from the
trigger pin's two dips, it spans about 80 mV. By Ohm's law, 80 mV / 51 Ω is about 1.6 mA: that is
how much the current through the shunt goes up and down.

### The trigger

The yellow band above is the trigger pulse of "The oscilloscope and the trigger": our firmware
raises its pin PC0 for 2.25 µs (18 ticks at 8 MHz), just before it checks the password. Time 0 is
the rising edge, the moment when the pin goes high. That is almost the same point of the program in
every capture, and "Lining up the captures" deals with the "almost". The oscilloscope also keeps the
4 µs before the edge.

The pulse has the same length for every password you type, so the pulse itself shows nothing about
the secret.

A real product gives no such pulse, and that does not make it safe. There the oscilloscope is
usually triggered from the lines that carry the messages in and out of the device [10]. We have not
tried that: every attack of ours in this README uses the pulse on PC0.

### Noise, and why we average

A real bench is noisy, and no two captures of the same attempt come out alike. So we average several
captures: we add them sample by sample and divide by how many there are. The chip's pattern is the
same in every capture, so it stays as it is. The noise goes up in some captures and down in others
at the same moment, so most of it cancels out.

Look at the green line of each panel, the noise that is left. All the panels have the same scale:

![One capture and the averages of 4, 16 and 64, each with half the noise of the one before](docs/img/probe_spa_2_noise.png)

The top panel is one of 64 captures of the attempt "0", the median one by its noise: sorted by how
noisy they are, one of the two in the middle. From here on we call it the typical capture. Its noise
is that capture minus the average of all 64. The panels below are the averages of 4, of 16 and of
all 64. The blue lines look alike, because the noise is small next to the chip's bursts. The bars at
the right show the size of the noise, for all the captures taken together. Four times as many
captures leave half the noise.

In the top panel the green line also has a dip near 7 µs. Every capture has such a dip, somewhere
from 5.6 µs to 7.2 µs after the trigger, when we think the chip starts to send its answer, FAIL: on
another of our boards the chip's serial output, TXD, went low in that time. The dip's moment changes
from one capture to the next, so the average keeps only a blur of it.

We measure the noise in mV rms, like the numbers at the right of the figure. The rms (root mean
square) is a kind of average size of the wiggles. A plain average would come out near 0, because the
ups and the downs cancel. So square each sample of the noise (multiply it by itself), average the
squares, and take the square root, written √. Four samples of +1, -1, +7 and -7 mV have the squares
1, 1, 49 and 49. The average of those is 25, and √25 = 5, because 5 × 5 = 25. So the four are 5 mV
rms.

<details>
<summary>Why the average of 64 captures keeps an eighth of the noise</summary>

Two noises that have nothing to do with each other also add up through their squares: 3 mV and 4 mV
rms make √(9 + 16) = 5 mV rms. That is between 7 mV, for two noises that always rise and fall
together, and 1 mV, for two that always go opposite ways. By the same rule, 64 noises of one size
add up to only √64 = 8 times one of them. The average divides that sum by 64, so it keeps 8 / 64, an
eighth.

</details>

M is spa.py's name for the number of captures it averages for each attempt. For any M:

```
noise left = noise of one capture / √M
```

| M | 1 | 4 | 16 | 64 |
|---|---|---|---|---|
| Noise left by the formula, in mV rms | 4.2 | 2.1 | 1.05 | 0.53 |
| Noise left in our captures, in mV rms | 4.2 | 2.1 | 1.1 | 0.55 |

The 4.2 mV is for all 64 captures taken together. One by one, they were from 3.5 mV to 6.7 mV rms
away from their average, and the typical one was 3.78 mV away. When no character stands out, spa.py
doubles M, and about 0.7 of the noise is left.

Most of this noise changes faster than the chip works, and much of it is radio. From 80 MHz to
110 MHz, a band (a range of frequencies) around FM radio, the median noise of the 64 captures was
2.7 mV rms. With every frequency counted, it was 3.78 mV. "What the probe sees" looks closer at the
radio stations.

### A trace is many waves at once

A song is low and high notes at the same time, and your ear tells them apart. A trace is like that.
With a calculation called the Fourier transform, the PC can take it apart into smooth waves. Each
wave has its own height and its own frequency: how many times a second it repeats. Adding the waves
up gives the trace back. So we can ask how much of a trace is slow and how much is fast, and that is
what "from 80 MHz to 110 MHz" means above.

A smooth wave of one frequency is called a sine wave, or a tone. A drawing with the frequency along
the bottom and the height of each wave going up is a spectrum. Here three waves are added up, moment
by moment. Their sum is one trace, and its spectrum has one bar for each wave:

![Slow, middle and fast waves, the trace they add up to, and its spectrum, one bar for each wave](docs/img/concept_waves.png)

Each bar has the color and the height of its wave. Slow waves are at the left, and fast ones at the
right.

### The filter

The chip's bursts come 8 million times a second, one every 125 ns, with faster wiggles inside each
tick. The radio is more than ten times faster than the bursts. The slow waves that a supply can
bring, for example when an LED blinks on it, are far slower. A filter weakens the waves of some
frequencies and lets the others through, so filters can take most of the noise away and keep most of
the chip's part:

![One trace taken apart into a slow, a middle and a fast wave, over a ruler of frequencies with a strip for each filter](docs/img/concept_filters.png)

Three filters work on the captures of the lessons. Each has a strip under the ruler of frequencies.
Follow a color down: it goes through where a strip is white, gets weaker where it is pale gray, and
ends where it is dark, because almost nothing is left. This table says when each one works and what
it weakens:

| Filter | Where it works | When | What it weakens |
|---|---|---|---|
| Bandwidth limit, 20 MHz | In the oscilloscope | Always: spa.py and cpa.py turn it on | What is faster than 20 MHz. FM radio still gets through it, weaker |
| High-pass filter, 0.5 MHz | In the PC | Always, unless you add `--raw` to the command | What is slower than 0.5 MHz, one repeat every 2 µs. At 0.5 MHz half is left, and below 0.3 MHz less than 2 % |
| Low-pass filter, 10 MHz | In the PC | Only with `--low-pass`, as in the lessons | What is faster than 10 MHz, one repeat every 100 ns. At 10 MHz half is left, and above 17 MHz less than 2 % |

The names say what passes: high-pass lets the high frequencies through, the fast part, and low-pass
the low ones, the slow part. After both, what is left lies mostly between 0.5 MHz and 10 MHz. The
chip's ticks, at 8 MHz, keep 86 % of their size. The faster wiggles inside each tick go, so the
bursts come out smaller and rounder.

The two filters in the PC work after the oscilloscope has sent the captures, so its screen does not
change.

In the next figure, the upper pair of panels shows the noise of one capture from a later part, where
we make an LED blink on the board's supply: every 5 µs the green line steps up or down. The lower
pair shows part of the typical capture, with the chip's bursts and the radio in it:

![The slow steps that the high-pass filter takes away, and the radio that the low-pass filter takes away](docs/img/probe_spa_3_filter.png)

The thin spikes in the upper pair are fast, so the high-pass filter lets them through. On the
lessons' board, without that LED, it changes little. The capacitors already keep R1's supply end
almost constant ("The board"), and the typical capture had only 0.8 mV rms of noise below 0.5 MHz.
This filter is there for slow noise, such as the LED's ("Noise on purpose: the LED").

The low-pass filter does most of the work here:

| | After the high-pass filter | After both filters |
|---|---|---|
| Noise, rms: the median of the 64 captures | 3.67 mV | 0.87 mV |
| The chip's bursts: the average of the 64, lowest to highest point | 77 mV | 52 mV |

The noise falls to about a quarter, and the bursts only to about two thirds. So, compared with the
noise, the bursts are almost three times as big as before. (The noise is from 4 µs before the
trigger to 24 µs after it, and the bursts from 2.6 µs to 8 µs.)

The lessons add `--low-pass` to every spa.py and cpa.py command because of the FM radio in the
probe's captures. When that radio is strong, spa.py needs fewer captures with the option, so the run
is shorter. With about half as much radio, the option made no clear difference: "Our other runs" has
the numbers.

### Lining up the captures

The oscilloscope takes a sample every 2 ns, by its own clock. The chip runs on another clock, and
the two do not wait for each other. So the same tick of the chip comes a little earlier in one
capture and a little later in another. In 64 captures of the same attempt, these shifts spread over
2.4 ns, a little more than the time between two samples. That matters where the trace is steep, on
an edge. There, in the probe's traces, a shift of 1 ns changes a sample by about 6 mV, more than the
3.78 mV of noise of the typical capture. So captures that are not lined up blur their average.

![The same edge in 16 captures, before and after spa.py lines them up](docs/img/spa_4_align.png)

These 16 captures come through the pickup of a later part and its amplifier. The noise is smaller
there compared with the signal, so the shift is easy to see. On the left, before spa.py lines them
up, the captures form a wide bundle. On the right, lined up, the same 16 fall on one line. The
numbers in the text are from the probe's captures.

spa.py lines up every capture with the first one, and its output calls this the alignment. Think of
two drawings on thin paper: you slide one over the other until they match. spa.py does it with the
2 µs after the trigger, where the chip runs the same instructions every time:

1. It copies both captures and takes most of the noise and the FM radio out of the copies, with a
   low-pass filter at 40 MHz.
2. It slides one copy up to 8 samples each way and keeps the shift that matches best, worked out to
   a fraction of a sample.
3. It moves the capture itself by that shift. The new values between two samples come from a
   straight line drawn from one to the other.

Lined up, the median one of the 64 captures was 3.3 mV rms away from their average instead of
3.78 mV. Most of that drop is above 80 MHz: the straight lines also smooth the fastest noise.

NewAE's own capture hardware, the ChipWhisperer, can take its samples in step with the chip's clock.
NewAE says that this "helps attacks succeed at much lower sampling frequencies than a conventional
oscilloscope" [22]. With an ordinary oscilloscope, we line the captures up in software.

From here on in this lesson, the figures show the captures the way spa.py uses them: lined up,
averaged (16 captures for each attempt in the figures; spa.py starts with 1) and filtered by both
filters in the PC, as `--low-pass` asks. A few show them as they came from the oscilloscope, and say
so.

### A wrong and a right first character

![A wrong and the right first character](docs/img/probe_spa_5_two_attempts.png)

Two attempts: "a" (wrong) and "d" (right). Here we use what we know of the password, to show the
idea. Look at the pair of deep dips just before the dotted line, at about 3.15 µs and 3.4 µs. Both
lines have it, because in both the chip is checking the first character. With "d" the loop goes
around again to check the second one, so the red line has the same pair again 1.25 µs later, at
about 4.4 µs and 4.65 µs. The blue line has no dip as deep there.

The blue line does not go flat when its check stops. The chip never rests: it goes on to get its
answer, FAIL, ready. So the end of the check is hard to find in one trace, and the attack compares
two. The two lines almost match until about 3.5 µs, because the chip runs the same instructions in
both attempts. At 3.375 µs, 27 ticks after the trigger, it compares the first character with the
password's. From the next tick, 3.5 µs, it runs different instructions in each attempt, and the
lines move apart.

The small differences before 3.5 µs come partly from the data: the character that the chip loads,
and what the previous attempt left in a register, a tiny memory inside the chip ("Each right
character shows up later"). The rest comes from the two filters in the PC, which spread a little of
each difference to the time around it.

### Try every candidate

For the first position, we try all 36 candidates, `a` to `z` and `0` to `9`, and also the reference:
"~", which is not one of the 36, so it can never be right. Then we subtract the reference's trace
from each candidate's trace, sample by sample:

![Each candidate minus the reference](docs/img/probe_spa_6_subtract.png)

With each of the 35 wrong candidates, the chip leaves the loop at the same moment as with the
reference and then does the same work. So from 3.5 µs on their differences stay within about 5 mV of
zero: noise, and small bumps from the data. With the right one, "d", it goes around the loop once
more, and the difference reaches 32 mV.

### A score for each candidate

To let the computer choose, we give each candidate a score, as NewAE's lab does [2]. Take the
candidate's difference from the reference at each sample, leave out the minus signs, and add up all
the samples of 8 µs, which are 4,000. Three samples of +3, -5 and +2 mV would add 3 + 5 + 2 = 10 mV.
A wrong candidate adds up only noise and small bumps. The right one adds up all those high peaks and
deep dips.

The score covers 8 µs because the difference of "d" lasts much longer than one round: from 3.5 µs to
about 9 µs in the figure above. With "d" the check ends 10 ticks (1.25 µs) later, so everything
after it comes 10 ticks later too: the chip gets its answer ready and hands it to its serial port.
Then it only waits for that port, in another loop, a tiny one that repeats every 5 ticks. A trace
that repeats every 5 ticks looks the same when it comes 10 ticks later, so from there on the two
traces match again, and more samples would add only noise. For the first character, the attack does
not know yet where the difference starts, so spa.py adds up the 8 µs after the trigger, which hold
most of it:

![The score of each candidate, first character](docs/img/probe_spa_7_scores_first.png)

The figure divides every score by the average of the 35 wrong ones. So the average wrong candidate
scores 1, and "d" scores 7.0, seven times that. Whether that is enough to be sure depends on how
much the wrong ones differ among themselves. The standard deviation measures that: it tells how far
numbers usually lie from their average. Here it is 0.245, and 25 of the 35 wrong scores lie within
0.245 of their average. "d" is (7.0 - 1) / 0.245 = 24 standard deviations above that average. This
count is the sigma that spa.py prints. The highest wrong one, "0" at 1.8, is at 3.3 sigma. A score
below the average has a negative sigma.

The candidate with the highest score is the leader.

<details>
<summary>The standard deviation and sigma, worked out with three small scores</summary>

The first line below works out the standard deviation of the other scores, and the second one the
leader's sigma:

```
standard deviation = √( sum of (score - average)² / (number of scores - 1) )
sigma = (leader's score - average of the others) / standard deviation of the others
```

Say that three wrong candidates score 8, 10 and 12 mV, and the leader 26 mV. The average of the
wrong ones is 10, and their distances from it are -2, 0 and +2. The squares of those, 4, 0 and 4,
add up to 8, and 8 / (3 - 1) = 4, whose square root is 2: the standard deviation, in mV. The leader
is at (26 - 10) / 2 = 8 sigma, a number with no unit.

</details>

spa.py takes the leader only if it passes two tests:

1. It is more than 5 sigma above the average of the other 35. That is the dashed line of the figure,
   at 1 + 5 × 0.245 = 2.2.
2. It passes test 1 again on new captures, M more of the leader and M more of the reference (M is
   the number of captures in each average). One capture with a burst of noise can lift a wrong
   candidate that far once, but rarely twice. A burst in the new reference would lift the score of
   any candidate, so spa.py also scores the other 35 with that reference, and the leader must be
   more than 2 sigma above them too.

If the leader fails, spa.py doubles M and tries the position again, up to M = 256. After that it
stops with an error.

A wrong character can still pass both tests by luck. Then the chip stops at it in every attempt of
the next position, and no candidate there is right. So when M has doubled twice at a position with
no winner, spa.py goes back and tries the position before it again with that M. If the same
character wins there again, spa.py keeps it.

The last character needs no sigma: spa.py takes the one that the chip answers `OK` to.

With more captures in each average, the right character is easier to tell from the others. Here are
the 36 candidates in other captures, each minus the reference. This figure shows them as they came
from the oscilloscope, with no alignment and no filter in the PC:

![The first character through the probe, at 1 and 16 captures](docs/img/plain_2_first_character.png)

The red line is the right "d", and the gray band is the 35 wrong candidates drawn on top of each
other, so it is wider than any one of them. Look from 3.5 µs to 8 µs. At the top, with one capture
of each attempt, "d" goes up to 52 mV away from zero, and the noise takes a wrong one up to 44 mV
away, so "d" is only a little ahead. At the bottom, with the average of 16 captures of each, "d"
still goes up to 46 mV away, and no wrong one goes farther than about 12 mV. That is why spa.py
doubles M when no candidate stands out.

### The next character

Now we know the first character. For the second one, the reference is "d~" and the candidates are
"da" to "d9". They all start with the right "d", so the chip runs the same instructions in all of
them until it checks the second character. That comes one round later, so the 8 µs of the score move
too. They now start at the point where "d" left its reference. spa.py finds it in the traces: the
first moment when the winner's difference is more than 5 standard deviations above the others' and
stays there for one tick.

That point does not have to be exact. The next character's difference starts 1.25 µs after the exact
point and lasts about 5.5 µs. In the eight runs of "Our other runs" the point came at most 0.8 µs
early or 1.0 µs late, and the 8 µs from there still held most of that difference. For the figure
below, it came at 3.45 µs, just before "d" showed up at 3.5 µs:

![The score of each candidate, second character](docs/img/probe_spa_8_scores_second.png)

"dr" wins, at 12.5 times the average wrong one. We go on like this, one position at a time.

### Each right character shows up later

Each right character adds a round, as in the drawing at the start of this lesson. Once you know
where to look, you can see the rounds by eye in a single capture, as it came from the oscilloscope,
with no average and no subtraction. The black marks show where, and we know them from the code. Look
at the deep dips there:

![One capture of a wrong attempt with one round, and one of the whole password with eight](docs/img/probe_spa_10_rounds.png)

Each comparison comes with two deep dips close together, one just before the mark and one at it. The
one between them is less deep. The upper trace has one such pair, and the lower one has eight, one
every 1.25 µs. The deep dips at the two ends of the trigger pulse come from the trigger pin, and the
other gray ones from what the chip does before and after the check.

Subtract the reference, as in "Try every candidate", and you see when each right character shows up:

![Each right character](docs/img/probe_spa_9_each_character.png)

Each line is a right prefix, the first characters of the password, minus its reference: "d" minus
"\~", "dr" minus "d\~", and so on. Each line looks like the one above it, moved 1.25 µs later: one
more round of the loop, 10 ticks. The black marks come from the code: 3.5 µs for the first
character, one tick after its comparison, and 1.25 µs more for each one after it.

The small bumps near 3 µs, the same in every line, come from the attempt before. When a check stops,
a register still holds the last byte it compared, and that byte changes the current a little when
the next attempt loads its first character there. The attack does not need these bumps. The CPA
lesson starts from the same fact: the data that the chip moves changes its current ("The power
follows the data").

### The answer leaks too

When a secret gets out through a side channel, we say that it leaks. The time of the chip's answer
can leak the password too, as in Kocher's timing attacks [7]: for each right character, the chip
hands its answer to its serial port 10 ticks later. spa.py does not time the answer.

### Run the SPA yourself

The bench is the one of "Set up the bench": the oscilloscope on and joined to the PC, both probes on
the board ("The probes"), the password firmware on the chip ("Load the firmware"), the serial
adapter plugged into the PC and miniterm closed. Type this in the `rfsnitch` folder:

```
venv\Scripts\python spa.py --port COM5 --probe --low-pass
```

Put your port in place of COM5; on Linux and macOS, run `venv/bin/python` with a port like
`/dev/ttyUSB0` or `/dev/cu.usbserial-XXXX`. This is a real run on our board, the bench of the photo
at the start of "Set up the bench":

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
| `auto offset, probe at +0 V:` | Ten trial captures ("probe" means a trial here) at an offset of 0 V: their lowest and highest voltage and, in parentheses, the same without the lowest and the highest 0.05 % of the samples. The end of the line says that, from the median sample (not printed), the dips go 2.1 times as far as the peaks | Some tens of mV on each side of 0. The larger peaks are negative, because the chip's bursts show as dips |
| `auto offset: +0.02 V, the window` | The offset that puts the signal in the middle of what the oscilloscope can record, and the lowest and highest voltage that it then records. A positive offset moves the window down, and the trace up on the screen | No warning at the end of the line |
| `position 0: 'n' at 8.9 sigma and -0.2 on new captures, M = 1, 6 s` | Position 0 is the first character, M is how many captures spa.py averages for each attempt, and 6 s is the time that all the captures for this line took. `n` led at 8.9 sigma, which is 8.9 standard deviations above the average of the others, but on new captures it came out a little under that average. It was noise, so spa.py does not take it | Both numbers above 5, as in the line of `d`: spa.py takes the character |
| `no character stands out at position 0: again with M = 2, 74 captures` | The same position again, with 2 captures of each of its 37 attempts, the reference and the 36 candidates: 2 × 37 = 74. The next positions start at this M | A few of these lines are normal |
| `position 6: '4', and the target answered OK` | The last character: it needs no sigma | It comes once, at the end |
| `963 captures in 140 s` | What the whole run took | At least 271 captures for this password, all at M = 1: 7 × 37, and 6 × 2 for a new capture of each of the first six leaders and of its reference |
| `alignment:` | How far the captures moved to line up with the first one, and the standard deviation of those shifts ("Lining up the captures") | Up to about 2 ns, with a standard deviation near 0.6 ns. A slow run of ours, on another board, found the password with 5.8 ns and 1.6 ns |

At position 3 the right `g` led at only 4.8 sigma, under 5. So spa.py did not test it on new
captures, its line has no number for them, and M went to 4 for the rest of the run. When spa.py goes
back one position, it prints a line with `position 1 again with M = 4`.

#### Our other runs

Your numbers will be different: they change from run to run, and with the radio around you. On the
bench of the run above we ran spa.py eight times in one day, and it found the password every time:

| Runs | Captures with `--low-pass` | Captures without it |
|---|---|---|
| The first four, with 5.2 mV to 5.3 mV rms of FM radio in the probe's captures, measured from 80 MHz to 110 MHz | 425 and 581 | 2,271 and 1,893 |
| Four more, two hours later, with about half as much FM radio | 963 and 579 | 503 and 1,197 |

The run above is the one with 963. Between the two sets we did other tests and hooked the probe on
again. Each set was four runs in a row: the first and the last had the option and the two in the
middle did not, so that a slow change on the bench would affect both kinds of run equally. On that
bench spa.py takes about 7 captures a second, so 1,000 captures take about two and a half minutes.

Five times in these eight runs, always at M = 1, a wrong character was above 5 sigma, at 5.6 to 8.9.
On new captures it reached only -0.6 to 0.5, so spa.py did not take it.

On that bench we also ran the lesson's command on five passwords that nobody knew. A script of ours
chose each one at random: 4 to 12 characters from `a` to `z` and `0` to `9`. It built the firmware
with the commands in the Makefile of [firmware/password/](firmware/password/) and wrote down only
the password's SHA-256, a fingerprint: you cannot read the password in it, but you can check an
answer against it. We did not open the .hex files. Only avrdude read them, to load the chip. spa.py
found all five, with 154 to 696 captures in 23 s to 103 s. The chip answered `OK` to each, and the
SHA-256 of each password matched the one written down.

#### The screen after a run

When the run ends, the oscilloscope shows the last capture, with the settings spa.py gave it:

![The oscilloscope's screen after a run of spa.py](docs/img/screen_spa_probe.png)

Look at the yellow line. It is one capture, with no average, and you can count the rounds of the
password check in it. The small blue triangle at the top marks the trigger, time 0. Start one and a
half squares to its right, at about 3 µs, and go on to five and a half squares, about 11 µs: the
line has seven pairs of deep dips, one pair for each round. They come every 1.25 µs, a little more
than half a square. The last attempt of a run is the last candidate of the last position, here
`dr3gcl9`, so the chip compared seven characters: six right ones, and the wrong `9`. The smaller
dips after 11 µs come from what the chip does once the check is over.

"The oscilloscope and the trigger" names the main parts of this screen. The M of `M 2.00us/`, at the
top, is the oscilloscope's own label: it has nothing to do with spa.py's M. The menu along the
bottom is the trigger menu: Coupling at DC and Noise Reject at Off, the two settings that "Let
Python reach the oscilloscope" asks for.

#### If spa.py does not find the password

Ctrl+C stops a run after the capture in progress. Before you move a probe or a clip, unplug the
serial adapter from the PC ("Good habits"). Plug it back in before the next run.

Ask these questions in order, and stop at the first no:

1. Does `venv\Scripts\python findscope.py` end with a line that starts with `scope:`? If not, see
   "Let Python reach the oscilloscope".
2. With the serial adapter plugged into the PC, does T.VCC read between 3.0 V and 3.3 V on the
   multimeter? If not, see "The probes".
3. Does the chip answer `OK` or `FAIL` in miniterm, or `ERR` with the AES firmware? If not, see
   "Check the chip". Close miniterm before you go on.
4. Does spa.py get a trigger? If it says `no trigger in 2 s`, check the trigger probe: its hook on
   the loop of T.TRIG, its ground clip on GND and its plug in EXT.
5. Is the `auto offset:` line free of a warning at its end? If not, the list below says what the
   warning asks for.
6. Does M stay at 4 or below? If not, the item on M below says what to try.

What each message asks for:

- If the `auto offset:` line says that `the traces span only` a few codes, check that the probe's
  hook holds the metal of T.VCC ("The probes").
- If spa.py's output mentions `a larger volts per division`, the signal went past the edge of the
  oscilloscope's window or came close to it ("The oscilloscope records a window of voltages"). Add
  `--volts-per-div 0.2`, one step above the 0.1 that `--probe` sets. Use the option, not the
  oscilloscope's scale knob: spa.py sets the scale itself. cpa.py warns the same way and takes the
  same option.
- If spa.py stops with `at the end of the search`, it could not line up a capture with the first
  one, which its message calls the template ("Lining up the captures"). Check that the probe's hook
  holds the metal of T.VCC, then the trigger probe, as question 4 says. In our runs this happened
  when the signal was weak, when we had just moved the 10X probe's tip, and when the trigger probe
  was loose. A loose trigger probe moved captures by more than 8 samples (16 ns), and spa.py looks
  no farther than that each way.
- If M keeps doubling, check that you gave `--low-pass`: in our runs above, M went up to 8 without
  it, and up to 4 with it. If it keeps doubling with `--low-pass` too, check that the probe's switch
  is at 10X and its hook holds the metal of the test point ("The probes"), and try the ground spring
  or the coax cable ("Less noise: a ground spring or a coax cable").

"Setup problems we met" has a table with other messages, and more of what went wrong on our bench.

#### What spa.py does, and its options

spa.py does all the steps of this attack:

1. It finds the oscilloscope, resets the chip and waits for its `password` line.
2. It sets up the oscilloscope. With `--probe`, channel 1 is in AC coupling, at 10X and 0.1 V per
   division, with its 20 MHz bandwidth limit on. The trigger is on EXT, rising, at 0.15 V. Each
   capture has 14,000 samples at 500 MSa/s, from 4 µs before the trigger to 24 µs after it. Then
   spa.py centers the offset on a few captures of the target.
3. For each position, it captures the reference and the 36 candidates, M times each (M is 1 to start
   with), lines the captures up, averages and filters them, and gives each candidate its score over
   8 µs. "A score for each candidate" says when it keeps the leader, doubles M or goes back.
4. It takes the last character when the chip answers `OK` to it, and stops.

`--averages M` starts with more captures per attempt. `--raw` leaves out the alignment and the
high-pass filter, and `--low-pass` adds the low-pass filter; both filters are in "The filter", and
spa.py stops with a message if you give `--raw` and `--low-pass` together. `--save FILE` keeps the
averaged traces of each position, as spa.py scored them, in a new `.npz` file, the format of the
Python package NumPy. `venv\Scripts\python spa.py --help` lists the others.

### See your own traces

[plot_spa.py](plot_spa.py) draws the traces of a run that spa.py saved. It needs Matplotlib, a
Python package that draws graphs. The first line below installs it, and you need that line only
once. The second runs the attack again, with the bench as in "Run the SPA yourself", and saves its
traces in `run.npz`. The third draws position 0 of that run, the first character:

```
venv\Scripts\python -m pip install matplotlib
venv\Scripts\python spa.py --port COM5 --probe --low-pass --save run.npz
venv\Scripts\python plot_spa.py run.npz 0
```

plot_spa.py puts the picture in the `rfsnitch` folder and prints its name:

```
run_position0.png: 'd' in red, the other 35 candidates in gray
```

The first time it takes longer, and it may say that Matplotlib is building the font cache.
Double-click the picture to open it. It is the figure of "Try every candidate" with your own
captures: each candidate minus the reference, during the 8 µs that spa.py adds up for the score. Red
is the character that spa.py took. It is the right one if the run found the password. Look for the
first tall peak that only the red line has, at about 3.5 µs. In our run of 963 captures, that peak
goes up to 14 mV. Later the red line gets 32 mV away from zero, and no gray line more than 11 mV.

For the second character, type 1 in place of 0, and so on. That peak comes 1.25 µs later each time
("Each right character shows up later"). Read its time on the axis, because the 8 µs of the picture
move too ("The next character").

When a gray line swings up and down by itself, a burst of noise got into that candidate's captures.
When all the lines swing together, the burst got into the captures of the reference, which is in
every difference.

For another run, type another name in place of `run.npz` in both lines: spa.py does not write over
an old file.

The first lesson ends here: the chip gave its password away through its current. The next lesson
takes an AES key, on the same bench, with another firmware and another attack.

## <a id="cpa-an-aes-key-from-many-power-traces"></a>Lesson 2, CPA: an AES key from many power traces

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

Eric Brier, Christophe Clavier and Francis Olivier described CPA in 2004 [6], and compared it with
the older Differential Power Analysis (DPA) of Kocher, Jaffe and Jun [5]. In its basic form, DPA
looks at one bit. It guesses a key byte too, works out one bit that the chip would have handled for
each message, and makes two groups of captures: those where that bit should be 1 and those where it
should be 0. Then it subtracts the average of one group from that of the other. With the right guess
the two averages differ at the moment when the chip handles that bit, and with a wrong guess they
hardly do [10]. Our CPA takes the 8 bits of a byte at once.

If your bench is still ready from the first lesson, you can run the attack before you read about it.
"Run the CPA yourself" has the firmware to load and the command, and our run there took 50 s. With
no bench, run it on our captures ("No bench yet? Attack our captures"). Then come back to see why it
works.

### AES in a few lines

AES-128 [23] is the Advanced Encryption Standard with a key of 16 bytes, 128 bits. It turns a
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
firmware does. All the times in this lesson are for our `aes_8mhz.hex`, on a chip at 8 MHz.

<details>
<summary>How we checked this AES</summary>

Our AES has the standard's S-box, its steps follow sections 5.1 and 5.2 of the standard [23], and it
computes MixColumns the way the AES proposal shows for 8-bit processors [24]. We compared its
answers with NIST's 284 known answer tests for AES-128 [25] (inputs whose right outputs NIST
publishes), with the example in Appendix B of the standard and, for 100,000 random keys and
plaintexts, with another AES library, PyCryptodome [26]. Every answer was right.

</details>

To know when the chip does each step, we ran the .hex files in a cycle simulator of ours, not in
this repository: a program that executes the chip's instructions and counts every tick. The times of
the steps in the figures below come from it. You do not need it, and the attack does not use it.
With 200 random plaintexts for each file, every ciphertext was right, and every encryption with
`aes_8mhz.hex` took the same 5,648 ticks from the trigger to the first byte of the answer.

The key built into the firmware is `dr3gcl4-40c3-key`: 16 characters, so 16 bytes. A computer keeps
each character as a number, from a table called ASCII: the letter `d` is 0x64, and the character `3`
is 0x33. These are the 16 bytes, byte 0 first, in hexadecimal:

| d | r | 3 | g | c | l | 4 | - | 4 | 0 | c | 3 | - | k | e | y |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 64 | 72 | 33 | 67 | 63 | 6c | 34 | 2d | 34 | 30 | 63 | 33 | 2d | 6b | 65 | 79 |

The attack does not know the key. Every CPA run in this README was on this one key.

### One capture of the encryption

![One capture of the encryption](docs/img/probe_cpa_1_one_capture.png)

The oscilloscope records 70 µs, from 5 µs before the trigger to 65 µs after it: 17,500 samples, one
every 4 ns. The whole encryption takes about 700 µs, but the attack only needs its start. The cycle
simulator tells when each step runs: AddRoundKey reads the 16 key bytes from 7.75 µs to 28.6 µs, and
SubBytes looks up the 16 bytes from 31 µs to 43.25 µs, one byte after another. The lower panel shows
the lookups of bytes 0 to 5. The capture is one of the 3,000 used below, the median one by its
noise, drawn as cpa.py uses it with `--low-pass`: lined up with the first one and through both
filters.

One capture does not show which value the chip looked up. We need many captures, and a way to
compare them with our guesses.

### The power follows the data

Inside the chip, each bit travels as the voltage on a tiny wire of its own, and changing that
voltage takes a little current. Our attack uses the simplest model: the eight wires of a byte start
at 0 V, and each 1 bit has to raise the voltage of its wire. So each 1 bit takes a little more
current than a 0, and the current follows the number of 1 bits in the byte, its Hamming weight: 0
for 0x00, 3 for the 0x31 of "AES in a few lines" and 8 for 0xFF. In a real chip the wires can start
from another value. Then what counts is how many bits change when the new value takes the place of
the earlier one. That number is the Hamming distance, and Brier, Clavier and Olivier use it. When
the earlier value is 0, the distance is the number of 1 bits [6]. The figure below shows that
counting the 1 bits is enough on our chip.

![The power follows the data](docs/img/probe_cpa_2_power_follows_data.png)

Here we cheat once, to show the idea. We know the key, so for each of 3,000 captures we work out
byte 0's S-box result and count its 1 bits. Each dot is one capture. Its column is its count of 1
bits, and its height is the value of its trace at 31.54 µs, where the traces follow the counts best,
about four ticks after the chip looks up byte 0. Inside a column, left and right mean nothing: the
dots are spread sideways only so that they do not hide one another. The red line joins the average
of each column: each 1 bit makes the dip about 1.4 mV deeper. More current pulls T.VCC down, so more
1 bits make a deeper dip. Most captures land in the middle columns: of the 256 values of a byte, 70
have four 1 bits, and only one has none.

Around the average of their column, the dots spread with a standard deviation of 2.8 mV, about twice
the difference one bit makes. Part of that spread is noise, and part is other data: at that moment
the chip already works on byte 1 too, which also changes from one capture to the next. That is why
one gray dot cannot tell you the bits. Many captures together can. Each red dot is the average of
one column. In an average most of the spread cancels out, as the noise does in the SPA lesson
("Noise, and why we average"), but the step of about 1.4 mV for each bit stays.

That step is only about a third of the 4 mV between two codes, the whole numbers that the
oscilloscope records ("The oscilloscope records a window of voltages"). It still shows, because the
noise pushes each sample up or down across the codes, and the average of many captures can fall
between two of them.

The attack cannot average all its captures as the SPA did: each capture has its own plaintext, so
that average would take away the effect of the data too. It keeps every capture and compares them
with its guesses.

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
0x00, close to 0. Brier, Clavier and Olivier call r the correlation factor [6]; it is better known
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
five rows. The 3,000 single captures have all their noise, so with them the right guess reaches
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

<details>
<summary>The attack on one key byte, as a program</summary>

This program attacks byte 0 in a run that you have saved. To save one, add `--save aes.npz` to the
command of "Run the CPA yourself": cpa.py writes its captures, lined up and filtered, into that file
in the `rfsnitch` folder. With no bench, take the file of "No bench yet? Attack our captures", and
write its name in the program in place of `aes.npz`. Save the program next to it, as `one_byte.py`,
and run `venv\Scripts\python one_byte.py`:

```python
import numpy as np
from rfsnitch.aes import SBOX

file = np.load('aes.npz')
message = file['plaintexts'][:, 0]      # byte 0 of each plaintext
traces = file['traces']                 # one row for each capture
traces = traces - traces.mean(axis=0)   # distance from the average, at each moment
size = (traces ** 2).sum(axis=0)

best = []
for guess in range(256):
    # predict: the 1 bits of the S-box result, one number for each capture
    ones = np.array([bin(SBOX[m ^ guess]).count('1') for m in message], np.float32)
    ones = ones - ones.mean()
    # compare: r at every moment
    r = ones @ traces / np.sqrt((ones ** 2).sum() * size)
    best.append(abs(r).max())           # the largest |r| of this guess
print(hex(np.argmax(best)), round(max(best), 3))
```

In Python, `^` is XOR. `ones @ traces` multiplies and adds up over all the captures, at every moment
at once, so the line that works out `r` is the formula in the folded part of "Guess, predict,
compare". On the 300 captures of our run in "Run the CPA yourself" the program prints the best guess
and its largest |r|, `0x64 0.641`, the same as cpa.py's table there for byte 0. Put 1 in place of
the 0 in `[:, 0]` and it attacks byte 1: `0x72 0.368`. cpa.py does the same for the 16 bytes, in
`attack()` of [rfsnitch/cpa.py](rfsnitch/cpa.py).

</details>

### Why after the S-box

The attack could also predict the byte that goes into the S-box, the XOR of the plaintext byte and
the key byte. The captures follow the 1 bits of that byte even better: its |r| is 0.840, at 8.54 µs,
and that of the S-box result is 0.59. But before the S-box the right guess always gets the same
score as a wrong one. Take a plaintext byte of 0x00, so that the XOR is the guess itself. The right
guess, 0x64, is 0110 0100, with three 1 bits. The guess 0x9B, the same one with every bit flipped,
is 1001 1011, with five. For any plaintext byte the two counts add up to 8, so when one goes up, the
other goes down by the same amount. That turns the sign of r around and keeps its size: both guesses
reach 0.840, and the attack cannot see which of the two is right.

A guess with one wrong bit is close too: its counts are off by only 1, and such guesses reach 0.57
to 0.65. A guess with more wrong bits can reach as much as the right one, at another moment: in
these captures 0x55 reaches 0.842 at 9.16 µs (the folded part of "The CPA through the pickup" says
where we think it comes from).

The S-box scrambles its input: flip one bit of the input and, on average, about 4 of the 8 bits of
the output change. So after the S-box the predictions of a wrong guess hardly resemble the right
ones, even when only one of its bits is wrong. For any key, their correlation with the right ones is
between -0.23 and +0.19.

### Every byte has its moment

So far we have looked at key byte 0. cpa.py attacks the other 15 in the same way, on the same
captures: plaintext byte 1 for key byte 1, and so on. The chip works on the bytes one after another.
Look at the red dots: each byte has its own best moment.

![One dot for each key byte, at the moment when it leaks most](docs/img/probe_cpa_5_moments.png)

In some rows the red dot comes soon after the gray mark, the byte's S-box lookup. In the others it
comes later, in most of them while MixColumns works. cpa.py does not know these moments: it looks at
every sample and takes the moment that leaks most. For 10 of the 16 bytes, that moment comes after
all the lookups. That is why the capture goes on to 65 µs. We tried the same 3,000 captures cut at
44 µs, right after the lookups: the attack did not find the key, and four of those ten bytes, 3, 7,
9 and 11, were still wrong. The other six of the ten also leak before 44 µs, less but enough.

The number next to a dot is the largest |r| of that byte's right guess, with all 3,000 captures.
Byte 15 leaks most, with 0.74. Bytes 1 and 6 leak least: the right guess of each reaches 0.30, and
the best wrong guess 0.18.

<details>
<summary>The same in detail, and why each byte peaks where it does</summary>

![When each byte leaks](docs/img/probe_cpa_5_each_byte.png)

Each row is one key byte: the r of its right guess along the capture. Do not compare the heights of
the rows: each is stretched so that its peak fills the row. The number next to a row is its real
peak, its largest |r|. The marks come from the cycle simulator. The circle is when the chip looks up
the byte in the S-box, the square when it stores the result in memory, and the triangle when
MixColumns reads it again.

Bytes 0, 4, 8 and 12 stay where they are in ShiftRows, so the chip stores them right after the
lookup. It keeps the others in its registers until it stores them in their new places, from 43.5 µs
to 46.25 µs. Bytes 1, 6, 11 and 12 end up in the last column, which MixColumns reads at about 71 µs,
after the capture ends, so their rows have no triangle.

Six bytes peak within 0.3 µs after a mark. The others peak later, up to 6.5 µs after the last mark
before their peak. The simulator marks only the loads and stores, and the chip uses the bytes at
other moments too. Most of these bytes peak while MixColumns works on their new column, or right
after it loads other bytes into the registers that held them.

Bytes 1 and 6 peak when no instruction reads or writes their value. We think that the chip puts them
on its wires anyway. Its registers go in pairs, and in our captures a register can leak while the
chip uses the other one of its pair (byte 6), as Papagiannopoulos and Veshchikov measured on an
ATmega163 [27]. It can also leak around an instruction whose code happens to hold the register's
number (byte 1).

</details>

### How many captures

With `--low-pass`, the whole key took from 200 to 600 of our captures. We took two sets of 3,000 on
our board one evening, and the 3,000 that this lesson has used so far are the first set.

Why hundreds? With few captures, chance gives every guess a large |r|, the wrong ones too. As the
captures add up, chance gives less and less, and what stays is what the chip really leaks. These are
the largest |r| of two key bytes in the first set, with `--low-pass`, as its captures add up in the
order we took them:

| Captures used | 50 | 100 | 200 | 300 | 1,000 | 3,000 |
|---|---|---|---|---|---|---|
| Byte 0, the right guess | 0.586 | 0.559 | 0.558 | 0.551 | 0.622 | 0.589 |
| Byte 0, the best wrong guess | 0.590 | 0.433 | 0.314 | 0.289 | 0.258 | 0.190 |
| Byte 1, the right guess | 0.555 | 0.440 | 0.317 | 0.334 | 0.290 | 0.298 |
| Byte 1, the best wrong guess | 0.639 | 0.424 | 0.331 | 0.306 | 0.226 | 0.179 |

A byte comes out once its right guess is above all the wrong ones. Byte 0 leaks more: its right
guess stays near 0.6, and from 100 captures on it is well ahead. Byte 1 leaks less, and its right
guess goes down to 0.3. It is just ahead at 100 captures, behind again at 200, and ahead from 300
on. The whole key waits for the last byte to come out, usually one that leaks little, and more noise
makes every byte wait longer.

cpa.py captures and attacks in turns. After every 50 new captures, or 100 with the command of "Run
the CPA yourself", it runs the attack on all the captures so far, and encrypts the first plaintext
with the key that it found. If the result is the ciphertext that the chip sent, the key is right,
and cpa.py stops. Nobody had to know the key in advance.

The number of captures also depends on luck, and part of that luck is which captures come first. So
we ran cpa.py's attack on each of the two sets 20 times, each time with the captures in a new random
order, lined up and filtered as cpa.py does, with `--low-pass` and without it.

![How many captures it takes](docs/img/probe_cpa_6_how_many.png)

Each line of the figure is the average, over the 20 orders, of how many key bytes were right. Here a
byte counts as right when its right guess has the largest |r| of the 256. A line reaches 16 only
when every order has the whole key. Most bytes come out quickly: with 100 captures, on average 11.0
of the 16 were right with `--low-pass`, and 8.8 without it.

This is how many captures it took until the whole key was right for the first time, where cpa.py
stops: the median of the 20 orders and, in parentheses, the lowest and the highest.

| | First set | Second set |
|---|---|---|
| With `--low-pass` | 300 (200 to 600) | 300 (200 to 500) |
| Without it | 400 (300 to 500) | 375 (250 to 550) |

The 20 orders shuffle the same 3,000 captures, so they share that set's noise: a new run brings new
noise, and can need more captures than any of them. The run of "Run the CPA yourself", with
`--low-pass`, found the key with 300 captures, and the same command without it, run right after,
with 400. "The setups side by side" compares the CPA eight ways on another of our boards.

<details>
<summary>How large must |r| be to beat chance?</summary>

The best wrong guess shows how large |r| must be to beat chance. In our two sets it was close to
this, where N is the number of captures:

```
best wrong |r| = about 5 / √N
```

With 100 captures, √100 is 10, so the rule gives 5 / 10 = 0.5. With 400 it gives 5 / 20 = 0.25. The
two sets gave 0.46 and 0.47 with 100 captures, 0.28 and 0.30 with 300, and both gave 0.26 with 400:
the medians of the 16 bytes, with `--low-pass`.

A byte comes out once its right guess is above the |r| that the rule gives. So an |r| of 0.5 needs
about 100 captures, and one of 0.25 about 400: half the |r| takes four times the captures.

The 5 is only what fits our captures, with 17,500 samples each and both filters, from 100 captures
to 400. With more, the best wrong guess falls more slowly than the rule says: with all 3,000 it was
still at 0.19 in both sets.

</details>

### The place of the right guess

You can skip this section and go on to "Run the CPA yourself". It is about a way to study an attack:
you must know the key to use it, and cpa.py does not need it.

To see how far an attack is from the right key byte, sort the 256 guesses of that byte by their
largest |r|, the largest first, and count how many are ahead of the right one. That count is the
place of the right guess. At place 0 the right guess is the first, and the byte is right.
ChipWhisperer's analyzer calls the count the partial guessing entropy, PGE, and we count it the same
way [4]. It is partial because it looks at one byte, a part of the key.

<details>
<summary>How the 16 right guesses reach place 0, and where the name comes from</summary>

![The place of the right guess](docs/img/probe_cpa_7_pge.png)

The figure follows the 16 key bytes in the first set, with the captures in the order they were
taken, with `--low-pass` on the left and without it on the right. We worked the places out every 10
captures up to 100, every 25 up to 200 and every 50 up to 1,000. With 10 captures, the right guesses
are anywhere in the list. Their places average 130 with `--low-pass` and 98 without it. Random
guesses would average 127.5, halfway between places 0 and 255. With few captures, a place jumps
around by chance, then the places fall.

The red line is the last byte to stay at 0. With `--low-pass` that is byte 1, together with byte 2:
it reaches 0 at 100 captures, goes back up more than once, as far as place 6 at 175, and stays at 0
from 300 on. Without `--low-pass` it is byte 9: it is still at place 155 at 200 captures, at place 1
at 300 and at place 2 at 350, too little to see in the figure, and at 0 from 400 on.

The name comes from the guessing entropy, the average number of guesses it takes to find a value,
which J. L. Massey studied in 1994 [28]. Standaert, Malkin and Yung use it to rate side-channel
attacks: the average number of key candidates still to try after an attack [29].

</details>

### Run the CPA yourself

The bench is the one of the first lesson ("Set up the bench"): the oscilloscope on, both probes on
the board, the serial adapter plugged into the PC and miniterm closed. Load the AES firmware, then
run cpa.py. With no bench, run cpa.py on our captures ("No bench yet? Attack our captures").

#### Load the AES firmware

The file is ready in [firmware/aes/](firmware/aes/), with the key `dr3gcl4-40c3-key`:
`aes_8mhz.hex`, for a chip at 3.3 V with an 8 MHz crystal, like ours. (The other .hex file there,
`aes_16mhz.hex`, is for a 5 V board at 16 MHz. Both also hold AVR-LibC's start-up and watchdog code,
under its own license.) With optiboot, the probes can stay on the board, as ours did. From the
`rfsnitch` folder, with your port in place of COM5:

```
avrdude -c arduino -P COM5 -b 57600 -p m328p -D -U flash:w:firmware\aes\aes_8mhz.hex:i
```

On Linux and macOS, write the file as `firmware/aes/aes_8mhz.hex`. When it works, avrdude ends with
`2260 bytes of flash verified` and `Avrdude done.  Thank you.`. If it ends in another way, look for
its message in "Load the firmware". On an Arduino UNO, load `aes_16mhz.hex` at 115200 baud instead.
We have run it on a Notduino at 16 MHz and 5 V.

<details>
<summary>Only if your chip has no bootloader: load the firmware with the USBasp.</summary>

Unplug the serial adapter from the PC and take both probes off the board ("Good habits"). Then use
the USBasp as "Load the firmware" says, from `firmware\aes` and with `aes_8mhz.hex` in place of
`password_8mhz.hex`: the command writes the fuses and erases the whole flash too, with the
bootloader if there is one. Put the probes back on before you plug the adapter in again.

</details>

Then check the chip. From the `rfsnitch` folder, open miniterm as in "Check the chip", with your
port in place of COM5:

```
venv\Scripts\python -m serial.tools.miniterm --dtr 0 COM5 38400
```

Opening the port may restart the chip, and then `aes` and `pt: ` show about 2 s later. If nothing
shows, that is normal too: wait 2 s and go on. Type 32 zeros and press Enter. Nothing shows while
you type, so count them. With the key above, the chip answers `b55522f3dd5d9d20324cd8b80f508af8`,
the ciphertext, then `pt: `. If it answers `ERR`, the line did not have exactly 32 hexadecimal
digits: type it again. Backspace does not erase: it reaches the chip as one more character. If the
chip stays silent, "Check the chip" says what to look at.

Close miniterm with Ctrl+] before you run cpa.py.

<details>
<summary>Only if you want another key: build the .hex files yourself.</summary>

The .hex files are ready, so build them again only to change the key or the code. You need avr-gcc 8
or newer and AVR-LibC [20]; "Load the firmware" says how to install them. In `firmware/aes/`, `make`
writes both .hex files again, and `make KEY=abcdefghij012345` builds them with another key, of 16
characters from `a` to `z`, `0` to `9` and `-`. Without make, run these four lines there one at a
time, with your key in place of `dr3gcl4-40c3-key`, and stop at the first error:

```
avr-gcc -mmcu=atmega328p -O2 -Wall -Wextra -std=gnu11 -DKEY=dr3gcl4-40c3-key -DF_CPU=8000000UL -o aes_8mhz.elf aes.c aes128.c
avr-objcopy -O ihex -R .eeprom aes_8mhz.elf aes_8mhz.hex
avr-gcc -mmcu=atmega328p -O2 -Wall -Wextra -std=gnu11 -DKEY=dr3gcl4-40c3-key -DF_CPU=16000000UL -o aes_16mhz.elf aes.c aes128.c
avr-objcopy -O ihex -R .eeprom aes_16mhz.elf aes_16mhz.hex
```

</details>

#### Run the attack

From the `rfsnitch` folder, with your port in place of COM5:

```
venv\Scripts\python cpa.py --port COM5 --probe --low-pass --traces 10000 --every 100
```

cpa.py calls each capture a trace. After every 100 traces it runs the attack and prints a line with
the key that it found. `does not check out` means that this key is still wrong: the first attacks
have too few traces, so let it run. `checks out` means that the key is right, and cpa.py stops. This
is a real run on our board, the bench of the photo at the start of "Set up the bench":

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
31.54 µs. Bytes 1, 3, 4 and 9 peaked at other moments too.

The last line says how far cpa.py moved the captures to line them up: up to 7.31 ns, where our SPA
run printed 1.38 ns. That is normal for the CPA, and no sign of a loose trigger probe. Another run
of ours through the probe printed 9.07 ns, and the one in "The CPA through the pickup" 9.34 ns, and
both found the key too. Part of it comes from the samples, which are 4 ns apart here and 2 ns apart
in the SPA. We have not measured where the rest comes from.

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

If cpa.py stops with a message or prints a warning, look for it in "If spa.py does not find the
password": the two programs share most of them.

If the key never checks out, look at the attack lines. While more pairs of digits stay the same from
one line to the next, the bench works: let it run. On our board the key took 200 to 600 captures
with `--low-pass` ("How many captures"). If most pairs still change after 1,000 traces, stop the run
with Ctrl+C. Unplug the serial adapter from the PC before you touch a probe ("Good habits"), and
check, in this order:

1. The command: it has `--probe` and `--low-pass`.
2. The probe of channel 1: its switch at 10X, and its hook on the metal of T.VCC ("The probes").
3. The trigger probe: its hook on the loop of T.TRIG, its ground clip on GND and its plug in EXT.
4. The warnings: if one asks for `a larger volts per division`, add `--volts-per-div 0.2` to the
   command.

Plug the adapter back in before the next run. "Setup problems we met" has a table with other
messages, and more of what went wrong on our bench.

#### What cpa.py does, and its options

cpa.py does all the steps of this attack:

1. It finds the oscilloscope, resets the chip and waits for its `aes` line.
2. It sets up the oscilloscope. With `--probe`, channel 1 is in AC coupling, at 10X and 0.1 V per
   division, with its 20 MHz bandwidth limit on. The trigger is on EXT, rising, at 0.15 V. Each
   capture has 17,500 samples at 250 MSa/s, from 5 µs before the trigger to 65 µs after it: the
   screen shows `Curr 17.5kpts`. Then cpa.py centers the offset on a few captures of the target.
3. It sends a new random plaintext for each capture, and keeps the trace with its plaintext and the
   chip's ciphertext. It lines up each capture with the first one and filters it, with the low-pass
   filter too when `--low-pass` asks for it.
4. Every 50 captures, or every N with `--every N`, it attacks the 16 key bytes on all the captures
   so far, as "Guess, predict, compare" explains. It stops as soon as the key checks out, or at
   1,000 captures, or at N with `--traces N`.

`--raw` leaves out the alignment and the high-pass filter, and `--low-pass` adds the low-pass
filter; both filters are in "The filter" in the SPA lesson, and cpa.py stops with a message if you
give `--raw` and `--low-pass` together. `--save FILE` keeps the traces as cpa.py attacked them in a
new NumPy file, and adds `.npz` to a name without it. `--load FILE` runs the attack again on such a
file, with no oscilloscope or chip; it refuses `--low-pass`, since the file holds its traces
filtered as in the run that saved them. "No bench yet? Attack our captures" has a file to try it on.
Ctrl+C stops a run before its next capture, so cpa.py may finish an attack first.
`venv\Scripts\python cpa.py --help` lists the others.

## How to stop these attacks

AES is not broken: its messages and answers alone do not give the key away. The chip did, because it
let us see its current while it worked on each byte of the key. Our firmware does nothing against
that, on purpose. What follows is what a designer can change. The ideas come from section 6 of [10],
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
in between, and the attempt never counts [10]. Only a right password sets the count back to 0.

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

The last three only make the attack longer, and they work better together than alone [10]. To test a
device of your own, attack it as the lessons do and count the captures. If the key does not come
out, the chip may still leak: cpa.py does not combine the two bytes of masking, and other attacks do
[10].

## What made this easy, and what a real device changes

| On our bench | On a real device |
|---|---|
| The board is ours, open on the table, with a shunt in its supply | The attacker must have the device, open it and put the shunt in ("The usual changes") |
| The firmware raises a pin just before the secret work | No such pin. The oscilloscope usually triggers on the lines that carry the messages to the chip [10], and the captures are lined up afterwards |
| We send any message we like | The attacker must see each message or each answer, and the chip must use one key many times |
| We know that the chip runs AES-128, and that each character of the password is one of 36 | The attacker has to find that out. The source code is not needed: cpa.py does not know when the chip handles each byte |
| Our chip is slow and does nothing else meanwhile. It runs AES as a program, one byte after another, and gives its key in hundreds of traces | A faster chip that does more at once usually shows less in each trace. An attack on the ESP32, a chip with a circuit of its own for AES, took fewer than 100,000 traces [30] |
| Nothing hides the leak, and the chip answers every attempt | The chip may hide the leak, or lock itself after a few wrong passwords ("How to stop these attacks") |

The way we do them, both attacks need a wire on the chip's supply, so nobody can run them over the
internet. Attack only devices of your own, or with the owner's written permission. The law on this
differs from country to country: look up yours first.

## You have done both lessons

You have taken a password and an AES key out of a chip. The two lessons end here, and the rest is
optional. Pick what you like:

- [The pickup: a transformer and a capacitor](#the-pickup-a-transformer-and-a-capacitor) is the
  transformer of our talk, with both attacks through it.
- [The rfsnitch PCB](#the-rfsnitch-pcb) is our own printed circuit board, with the pickup already
  soldered: how to join it to the Notduino, and both attacks through it.
- [What to buy first](#what-to-buy-first) says what to measure with after the probe.
- [The setups side by side](#the-setups-side-by-side) compares eight ways to measure one chip, and
  [NewAE's CW502 amplifier](#newaes-cw502-amplifier) is about one of the amplifiers in it.
- [Experiments with the probe](#experiments-with-the-probe) shows where the noise comes from and how
  to lower it, and [The parasite radio](#the-parasite-radio) plays the music station in that noise.
- [At 16 MHz and 5 V, as on an Arduino UNO](#at-16-mhz-and-5-v-as-on-an-arduino-uno) and
  [A differential probe: NewAE's CW501](#a-differential-probe-newaes-cw501) run the same attacks at
  a faster clock, and with a probe made for the job.
- [Real targets](#real-targets) is about boards that were not built to be measured.
- [Where to go from here](#where-to-go-from-here) has exercises and what to read next, and
  [Questions that everybody asks](#questions-that-everybody-asks) has short answers.

### Our boards, by number

From here on, our Notduinos go by number. The first is the kind that you build. Come back to this
table when a later section names another one:

| Board | Shunt at R1 | Capacitors on its supply | Where you meet it, for example |
|---|---|---|---|
| First | 51 Ω | All of the kit's | The lessons, "What the probe sees", "Along the supply" |
| Second | 51 Ω | Only C1 | "A second board, with only C1 on its supply" to "Less noise: a ground spring or a coax cable", "The attacks on the second board" |
| Third | 10 Ω, soldered. Some of our older photos show it with receptacles there, small sockets for a part's legs | Only C1 | "The transformer", "The pickup's bench" |
| Fourth | Receptacles for a plug-in shunt or our pickup | Only C1 | "The SPA through the pickup", "The CPA through the pickup", "The rfsnitch PCB", "The setups side by side", "At 16 MHz and 5 V, as on an Arduino UNO" |

On the last three, C2 to C7 are left out. Only C1, after R5, steadies their supply, so noise there
moves T.VCC much more than on the first.

On the third and the fourth board, a 100 nF capacitor that the kit does not have, under JP2, joins
T.VCC to the SMA connectors, so a coax cable from X1 gets T.VCC's changes with no jumper on JP2. The
fourth also has receptacles at R5, C1 to C9 and the crystal, and an ATmega328P that we bought new.
All its capacitors are C0G, a ceramic whose value barely changes with time or temperature ("What the
pickup needs"). On that board the 10X probe's tip goes on JP2's pin 2, the chip's end of R1 and the
same point as T.VCC, because its T.VCC test point gave our probe a poor contact.

## What to buy first

If you have no oscilloscope yet, read "You need" before you pay for one: spa.py and cpa.py drive one
model, the Siglent SDS1202X-E. This is what to measure with, in the order we advise:

1. Start with the 10X probe of "You need" on the kit's 51 Ω shunt. The lessons need nothing more.
2. Then build our pickup, a transformer and a capacitor that read the voltage across the shunt. With
   no amplifier it needs a T1-1T-X65+ transformer, an eight-pin socket for it, a 100 nF C0G
   capacitor, a 10 Ω resistor for R1, an SMA connector, thin insulated wire, a coax cable from SMA
   male to BNC male and a 50 Ω feed-through terminator ("What the pickup needs", "The pickup with no
   amplifier"). The transformer and the capacitor together cost about as much as a kebab ("Our talk
   at 40C3"), and the other parts cost extra. The rfsnitch PCB is this pickup already soldered: with
   it you need only the coax cable and three jumper wires ("The rfsnitch PCB").
3. Leave the amplifier for later, or do without it. We tried two behind the pickup, a small
   amplifier module and NewAE's CW502: the traces got bigger on the screen, their noise grew with
   them, and no attack got faster.

The pickup helps when the supply's voltage moves. The table below has the captures that five setups
took on our fourth board, with a quiet supply and with a noisy one. For the noisy one, we added a
red LED to the board's supply and made it blink 100,000 times a second ("Noise on purpose: the
LED"). Three of the setups are new to you. A ground spring is a short spring next to the probe's
tip, in place of the long ground clip. The coax cable goes from X1 to channel 1, in place of the
probe ("Less noise: a ground spring or a coax cable"). NewAE's CW501 is a probe with two tips, one
for each end of the shunt, and no ground clip.

Each cell goes from the best run to the worst, and a single number means that every run took the
same. For the key, we attacked the captures of each run in 20 random orders, as in "How many
captures", and took the median. spa.py ran with `--low-pass` in the first three rows, and cpa.py ran
without it in all five.

| Setup, and its shunt | Password, quiet | Password, noisy | Key, quiet | Key, noisy | What else it needs |
|---|---|---|---|---|---|
| 10X probe, long clip, 51 Ω | 271 to 579 | 271 to 579 | 250 to 300 | 300 to 350 | Nothing: it is the probe and the shunt of the lessons |
| 10X probe, ground spring, 10 Ω | 271 to 811 | 1,043 to 1,197 | 200 to 225 | 300 to 350 | Something that holds the probe still |
| Coax cable from X1, 10 Ω | 271 | 503 to 579 | 100 to 150 | 200 | On a kit, a jumper on JP2's pins 2 and 4 |
| Pickup, no amplifier, 10 Ω | 271 | 271 | 150 to 200 | 150 | The parts above |
| CW501, 10 Ω | 271 | 271 | 100 to 150 | 150 | Its CW503 supply, on before the board and off after it ("The CW501 and its supply") |

271 is the fewest that spa.py can take for our password. On the noisy supply only the pickup and the
CW501 took 271 every time: they read the difference between the shunt's two ends. The other three
read one end, so they also see the supply move.

For the 10X probe, keep the kit's 51 Ω. With the long clip and 10 Ω on the same board, ten runs of
spa.py took 271 to 1,201 captures with the quiet supply, and ten took 846 to 1,386 with the noisy
one ("More captures through the 10X probe"). The spring and the cable need no 10 Ω either: on the
51 Ω of our second board, with no LED blinking, every spa.py run through them took 271 captures
("Less noise: a ground spring or a coax cable").

Your board may behave differently. Our fourth board has only C1 on its supply, so the LED moves that
supply a lot. On our first board, built as the kit ships, the LED barely changed the probe's
captures ("Noise on purpose: the LED"). We have not run the pickup with no amplifier on such a
board, so we cannot say how much it gains you there.

## The pickup: a transformer and a capacitor

The 10X probe has found the password and the key, so the lessons do not need this part. The pickup
is another way to read the shunt, with less noise in its traces. It is a small transformer with a
100 nF capacitor in series. The two go across the shunt, and a coax cable takes what comes out of
the transformer to the oscilloscope, straight or through an amplifier.

The probe reads one end of the shunt against GND, so it also sees each movement of the supply. The
pickup reads the voltage between the shunt's two ends, and puts no ground clip there ("A
differential probe, and the pickup"). It also does not divide the signal by 10, as the 10X probe
does before the oscilloscope adds its own noise.

On our fourth board, spa.py found the password through the pickup in 271 captures, the fewest it can
take. An LED that blinked on the supply to add noise did not change that ("What to buy first"). That
section has the 10X probe's numbers too.

The drawing shows the whole chain, from the chip's current to the screen. The sections below take it
part by part: the transformer with its capacitor (3), the amplifier (4), which you can leave out,
and the coax cable with its 50 Ω terminator (5).

![Our pickup's bench, drawn](docs/img/setup_lessons.png)

To build a pickup, go to "What the pickup needs", "Build the pickup", "Wire it", "The pickup with no
amplifier" and "The SPA through the pickup", in this order. The sections before them say how it
works: you can read them later. If you have the rfsnitch PCB, the pickup is already soldered: go to
"The rfsnitch PCB".

### The coil

A coil is a wire wound in turns. A current through it makes a magnetic field, the kind a magnet has.
A steady current makes a steady field, and then the coil acts as a plain wire: a coil of one of our
transformers reads 0.2 Ω on a multimeter. When the current changes, the field changes, and a
changing field makes a voltage in the coil that pushes against the change: the faster the change,
the harder the push. So a coil lets a steady current through and holds back fast changes, the
opposite of a capacitor. A heavy wheel in a water pipe does the same:

![A coil as a heavy wheel in a water pipe](docs/img/concept_coil.png)

### The transformer

A transformer is two coils of wire around one core, a piece of magnetic material. A changing current
in the first coil, the primary, makes a changing magnetic field in the core, and that changing field
makes a voltage in the second coil, the secondary. A steady current makes a steady field, which
makes no voltage. So a transformer, like a capacitor, passes only changes.

In our pickup the shunt drives the primary. The primary's two ends go to the shunt's two ends, one
of them through the 100 nF capacitor. So each change of the voltage across the shunt pushes a little
current through the primary, and a voltage comes out of the secondary. Most of the current from the
supply still goes through the shunt.

Our transformer, the Mini-Circuits T1-1T-X65+, is 1:1: the secondary gives about the voltage the
primary gets [31], so it does not make the signal bigger. It is made for changes from 0.08 MHz to
200 MHz [31]. The chip's bursts repeat 8 million times a second (8 MHz), inside that range. A lone
coil would hold back changes that fast. The transformer lets them through: "Impedance: the pickup on
the shunt" below says why. No wire inside the transformer joins its two coils: the voltage gets
across through the core. If you swap the two ends of either coil, the voltage on the secondary turns
upside down.

![A transformer with a steady and with a changing current](docs/img/concept_transformer.png)

Why a transformer, when a capacitor by itself also passes the changes? In our tests, with nothing
else on the supply, a 100 nF capacitor from the chip's end of the shunt to the amplifier did about
as well. The transformer does two things better:

- It leaves out most of what moves both ends of the shunt together. A supply is never perfectly
  steady. When its voltage changes slowly, both ends of the shunt go up and down together. The
  capacitor passes that movement on, because the amplifier then sees one end of the shunt against
  GND. The primary is across the shunt and gets only the difference between the two ends, so little
  of a slow movement reaches it.
- It keeps most of the jump at power-on away from the amplifier ("What the transformer keeps away
  from the amplifier").

The figure shows the first one, on our fourth board. On the left, a coax cable takes the voltage at
the chip's end of the shunt to the oscilloscope, through a capacitor and with no transformer. On the
right is the pickup with no amplifier. Compare the two lower panels, where an LED blinks on the
supply 100,000 times a second, or 100 kHz ("Noise on purpose: the LED"), slow next to the chip's
8 million. It makes the whole supply climb and fall, so both ends of the shunt move together:

![Four captures: with the LED blinking, the coax cable shows big slow waves and the pickup almost none](docs/img/setups_led.png)

The chip's bursts are the dips of the orange line through the cable, and its peaks through the
pickup. The blue line is the same capture smoothed, to leave the bursts out: each point is the
average of the 250 ns around it. With the LED off it spans 29 mV through the cable, from its lowest
point to its highest, and 12 mV through the pickup. With the LED blinking it spans 179 mV through
the cable and 11 mV through the pickup.

In the same tests, spa.py found the password with the LED off in 271 captures through both. With the
LED blinking it took 501 to 579 through the cable, and still 271 through the pickup ("The setups
side by side"). This board has only C1 on its supply. On a kit, do not expect waves this big: C6
keeps the supply almost constant ("Noise on purpose: the LED").

A fast movement of the supply does get through the transformer. The chip holds a little charge, like
a small capacitor. To follow a fast movement, the chip's end of the shunt needs a current. That
current comes through the shunt, and the primary sees it. We tested this on our third board ("Our
boards, by number"), with an LED blinking on its supply at several speeds. The capacitor with no
transformer was the 100 nF one under that board's JP2, which joins T.VCC to the SMA connectors:

| The LED blinks at | Its noise through the transformer, compared with its noise through the capacitor |
|---|---|
| 100 kHz | About 56 times weaker |
| 3 MHz | A third to a half as strong |
| More than about 9 MHz | Stronger |

With no transformer, a smaller capacitor lets less of the slow changes through, the supply's and the
chip's own. With 1 nF in place of the 100 nF, a 100 kHz wave fed into the supply came through about
17 times weaker, and the chip's signal at 8 MHz about as strong. The pickup keeps its 100 nF.

### The amplifier and the 50 Ω load

The voltage across the shunt is small, so an amplifier can make it bigger before the oscilloscope
records it. You can leave it out, and for a first pickup we advise that ("What to buy first"). On
our fourth board it made the chip's signal and the noise bigger by about the same factor, and no
attack faster ("The setups side by side"). With no amplifier, the coax cable goes from the
transformer's SMA connector to channel 1, through the 50 Ω terminator, and spa.py and cpa.py take
`--volts-per-div 0.02` ("The pickup with no amplifier"). In that case, skip the folded part and the
last paragraph.

<details>
<summary>Our amplifier: how many times bigger it makes the signal</summary>

Ours is an LNA, a low noise amplifier, made to add little noise of its own. It is marked "Gain:
32dB" and "Vcc: 5V". Its gain is how many times bigger it makes the signal, here in decibels (dB).
20 dB is 10 times in voltage, and 6 dB is about 2 times. When decibels add up, the times multiply:
32 dB is 20 + 6 + 6, so about 10 × 2 × 2 = 40 times. For any other number of decibels, use a
calculator: times = 10^(dB / 20), 10 to the power of dB / 20.

We measured about 32 times, the same number as the decibels only by coincidence. On the Notduino
with our earlier pickup ("Build the pickup"), we looked only at the part of the chip's signal at
8 MHz, the clock's frequency: a smooth wave that rises and falls once each tick. From its lowest to
its highest point (peak to peak) it was 12 mV at the chip's VCC pin and 382 mV at the amplifier's
output, through the transformer and the amplifier together: 382 / 12 is about 32. The transformer
loses a little of the signal [31], a small part of what is missing from the 40. On our fourth board,
with a smooth wave fed into the supply, the amplifier by itself gave about the same: 31 to 32 times,
from 5 MHz to 10 MHz ("A tone on the supply, from 0.1 MHz to 30 MHz"). The marking is for 50 Ω on
both sides of the amplifier. Our 10 Ω shunt is not that, so our gain and the marking need not agree.

</details>

A coax cable, a wire inside a round shield, takes the signal to the oscilloscope. Ours is made for
50 Ω. A multimeter does not show those 50 Ω: along the wire it reads close to 0 Ω, and nothing joins
the wire to the shield. They tell how the cable treats a fast change. While a change runs along the
cable, each volt of it comes with a current of 20 mA, as in a 50 Ω resistor (1 V / 50 Ω).

What is at the far end of the cable is called the load, and that current has to go into it. A 50 Ω
load takes all of it, and the change ends there. The oscilloscope's own input is 1 MΩ and takes
almost none of it. So nearly all of the change bounces: it turns around and runs back up the cable,
and it mixes with the signal that comes after it.

A terminator, a 50 Ω resistor in a small plug on channel 1, gives the cable its 50 Ω load, and
channel 1 measures the voltage across it. Water shows the difference: a wave turns back at a wall
and ends on a beach. In the drawing, look at which waves come back:

![A wave that turns back at a wall and one that ends on a beach, next to the pickup's coax cable with no terminator and with its 50 Ω terminator](docs/img/concept_load.png)

Keep the terminator on with the pickup, also with no amplifier, as in our runs: the amplifier and
the transformer are both made for 50 Ω. Our first runs with the rfsnitch PCB had no terminator, and
spa.py still took only 271 captures ("The rfsnitch PCB"). Where this README says "into 50 Ω", it
means with that load at the end.

The terminator also joins the signal to GND through 50 Ω. That does no harm here, because no steady
voltage comes through the transformer. Never put it on a coax cable from X1, one of the board's own
SMA connectors, with a jumper on JP2. That cable has T.VCC's 3 V on it, and the terminator would
pull T.VCC down until the chip resets ("Less noise: a ground spring or a coax cable").

The amplifier's output also has a limit, which its seller does not give. On our fourth board the
chip's highest peaks stopped at about +0.9 V into 50 Ω, so their tops come out flat. Leave them so:
both attacks still found the password and the key ("The SPA through the pickup", "The CPA through
the pickup"). "The pickup at 16 MHz and 5 V" has the measurements, and what keeps the tops whole: a
10 dB attenuator, a small SMA part between the transformer and the amplifier that makes the signal
smaller. The attacks do not need it.

### Where the secondary gets its ground

The secondary needs a ground too, and here a ground makes no short circuit, because no wire joins
the secondary to the shunt. The secondary's two ends go to an SMA connector, a small round one that
the coax cable or the amplifier screws onto. One end of the coil goes to its center pin, the other
to its shell, the metal around it. You solder this connector on yourself ("Build the pickup"). We
call it the transformer's SMA connector.

With nothing screwed on, the secondary has no ground of its own, like a battery on a table. The
shield of the coax cable joins the shell to the oscilloscope's ground, through the amplifier or,
with no amplifier, straight. Either way, the end of the coil on the shell becomes the oscilloscope's
0 V. The changing field makes a voltage between the coil's two ends. One end stays at 0 V, so the
other end, the one on the center pin, goes above and below 0 V:

![Where the secondary gets its ground](docs/img/concept_ground.png)

From then on the shell, and every metal part screwed to it, is the oscilloscope's ground. On our
bench that is also the board's GND. The trigger probe's ground clip joins the two ("Wire it"), and
so do the ground wires of the USB cables, since the oscilloscope and the serial adapter both go to
the PC by USB. So keep that metal off the board. On a point at VCC it makes the same short circuit
as a ground clip there ("A ground clip goes only on GND").

### Impedance: the pickup on the shunt

You can build and run the pickup without this section.

Impedance is how much a part holds back a current that changes, in ohms. For a resistor it is its
resistance, at any speed of change. A capacitor holds back slow changes more than fast ones, and a
coil fast ones more than slow ones.

The transformer is sold as a 50 Ω part: it is made to work with 50 Ω on each side, and has no 50 Ω
inside it. What you join to the secondary is its load. With no amplifier, the load is the 50 Ω
terminator. With ours, it is the amplifier's input, 50 Ω by its seller's word. We have not measured
that input. The 10 dB attenuator of "The pickup at 16 MHz and 5 V" makes a signal about 3.2 times
smaller into 50 Ω. In front of our amplifier the trace came out only 2.5 to 2.7 times smaller, apart
from the peaks that the amplifier flattens. At 8 MHz the trace's lowest point went from -0.54 V to
-0.20 V. So by our calculation the input is above 50 Ω.

The chip's 8 MHz is well inside the transformer's range. There, both coils have about the same
voltage. The load's current flows through the secondary too, and it makes a magnetic field against
the primary's. That undoes most of what makes a lone coil hold back changes, so about as much
current flows in the primary as in the load. By V = I × R, the same voltage and the same current
mean the same ohms: the primary holds the changes back only as much as the load does, about 50 Ω.

Each change of the current from the supply then finds two paths side by side: the 10 Ω shunt and the
pickup's 50 Ω. Both have the same voltage across them, so by I = V / R the shunt takes five times
the current of the pickup. Of every six parts, five go through the shunt and one through the pickup.
A change of 1 mA makes 5/6 mA × 10 Ω = 8.3 mV across the shunt. With no pickup it would make 10 mV.
Those 8.3 mV are about what the amplifier or the oscilloscope gets. So the pickup costs at most
about a sixth of the signal, and both attacks work with what is left. With a load above 50 Ω, it
costs less.

At 8 MHz, part of each change in the chip's current comes from the charge that the chip itself
holds. That part does not go through the shunt or through the pickup ("A bigger shunt: more signal,
and more noise"). The drawing takes the seller's 50 Ω and leaves that part out:

![Impedance, and the pickup across the shunt](docs/img/concept_impedance.png)

The transformer already passes only changes. The 100 nF capacitor in series with the primary is
there because of the steady current. To a steady current the primary is only a wire, with less than
an ohm. Without the capacitor, most of the chip's steady current would go through that wire and miss
the 10 Ω shunt. The transformer's data sheet allows 30 mA of it [31], so a chip that takes more
needs the capacitor. Ours takes under 3 mA at 8 MHz, and leaving the capacitor out should change
little.

The capacitor holds back almost nothing of the chip's fast changes. Its impedance in ohms is
1 / (2 × π × f × C), where f is the frequency in hertz, C is the capacitance in farads and π is
about 3.14. 100 nF is 0.0000001 F and 8 MHz is 8,000,000 Hz, so here it is
1 / (2 × 3.14 × 8,000,000 × 0.0000001) = 0.2 Ω. At a frequency ten times lower it is ten times as
much, 2 Ω. With 1 nF, a capacitor a hundred times smaller, it is a hundred times as much, 20 Ω at
8 MHz.

The drawing shows where the steady current goes, without the capacitor and with it:

![What the pickup's capacitor does](docs/img/concept_bypass.png)

### What the transformer keeps away from the amplifier

You can build and run the pickup without this section.

The transformer also helps when the board powers up. Our third board has no large capacitor to slow
the rise of its supply, so at power-on the supply goes from 0 V to about 3 V in 20 µs to 100 µs. A
100 nF capacitor with no transformer passes the fast part of that rise to the amplifier, as a pulse.
The transformer passes only the small difference across the shunt.

We put a 50 Ω load in the amplifier's place and measured the highest pulse: 820 mV through that
capacitor, and 72 mV through the transformer. The amplifier's seller gives no limit for its input,
so we do not know whether 820 mV would harm it.

<details>
<summary>The drawing: power-on through a capacitor and through the transformer</summary>

![What the transformer keeps away from the amplifier at power-on](docs/img/concept_protect.png)

</details>

### Across the shunt with two probes and Math

Two probes can also show the voltage across the shunt. The lessons and our pickup do not measure
this way, so you can skip this section. Both clips go on GND, and one tip on each end of the shunt.
The oscilloscope's Math function then subtracts channel 2 from channel 1, point by point [12]. That
works for slow signals far above the noise [13], but the chip's changes are fast and small.

Both ends of the shunt can also move together, for example each time an LED on the supply blinks, as
ours does in "Noise on purpose: the LED". That shared movement is called the common mode. Math
removes all of it only if the two probes and the two channels are exactly equal, and they never are
[13]. If channel 1 reads 1 % higher than channel 2, 1 % of the common mode stays. If one channel is
a little later than the other, some of it stays too. The faster the common mode changes, the more of
it stays [13].

In the drawing, the wide wave is the common mode, and a little of it is left after Math:

![Across the shunt with two probes and Math](docs/img/ground_math.png)

### A differential probe, and the pickup

A differential probe does the subtraction of "Across the shunt with two probes and Math" inside the
probe itself. It has two tips, neither of them a ground clip, and an amplifier that sends their
difference to one channel [13], as long as both tips stay within the voltages its manual allows
[32]. It ignores what is common to both ends of the shunt far better than two probes and Math, over
a wider range of frequencies [13], [32]. We have one, NewAE's CW501, and "A differential probe:
NewAE's CW501" compares it with a 10X probe and with the pickup.

Our pickup puts no ground on the shunt either, so it makes no short circuit. The transformer's
primary sits across the shunt and touches no ground, no wire joins it to the secondary, and one end
of the secondary becomes the oscilloscope's ground ("Where the secondary gets its ground"). The
transformer's data sheet promises nothing about how much voltage it can hold between its two coils
[31], so keep it on low-voltage boards, at 3.3 V or 5 V. "The transformer" says how much of a moving
supply still gets through it.

![Across the shunt with no ground clip on it](docs/img/ground_differential.png)

### What the pickup needs

You keep the bench of "Set up the bench", all but the 10X probe on channel 1. If you have one board,
do the two lessons first: the 10X probe needs fewer captures on the kit's 51 Ω shunt than on 10 Ω
("What to buy first"). Then, for the pickup, buy the parts below, or only the coax cable and three
jumper wires if you have the rfsnitch PCB ("The rfsnitch PCB"):

| Part | What to look for |
|---|---|
| The transformer, a Mini-Circuits T1-1T-X65+ [31] | If it is sold out, its maker also sells the T1-1T+, with the same ratings and the same pin numbers (https://www.minicircuits.com/pdfs/T1-1T+.pdf). Its leads stick straight out of its sides, so you would have to bend them down to plug it into the socket below. We have not tried that one |
| A 100 nF capacitor, C0G, also called NP0 | A ceramic whose value barely changes with temperature and time. Ours is a small block with no wire legs, 3.2 mm by 1.6 mm, a size that shops call 1206 |
| A 10 Ω resistor | With wire legs, like the kit's. It goes at R1, in place of the kit's 51 Ω ("The shunt's size" says why) |
| An eight-pin socket for a chip | Shops call it a DIP-8 socket. Ours has turned pins, which are round. The transformer plugs into it, as in the photos of "Build the pickup" |
| An SMA connector, female | A female one has its thread on the outside and a hole in its center. One with a pin in its center is an RP-SMA, which does not go with an SMA cable. Ours has a flange, a flat piece of metal at its base, to solder to. You solder it to the transformer's socket |
| Thin insulated wire | Two short pieces, from the pickup to the shunt's two ends |
| A 50 Ω coax cable, SMA male to BNC male | A male SMA has a nut that turns and a pin in its center. One with a hole there is an RP-SMA |
| A 50 Ω feed-through terminator, BNC | "Feed-through" means a connector at each end: one goes on channel 1, and the cable goes on the other. A plain terminator is a cap with one connector, with no place for the cable |

To tell the connectors apart, look for a hole or a pin in the center, and for a part that turns
around it:

![SMA and BNC connectors, female and male, the 50 Ω terminator, and two wrong parts crossed out](docs/img/concept_connectors.png)

You can leave the amplifier out: on our fourth board it made the traces bigger on the screen and no
attack faster ("What to buy first"). Our figures in "The SPA through the pickup" and "The CPA
through the pickup" are with it. Without it, add `--volts-per-div 0.02` to the commands, as "The
pickup with no amplifier" shows. With the amplifier you also need:

- The amplifier, an LNA (low noise amplifier) module with SMA connectors. Ours takes 5 V from its
  USB-C socket. Its seller gives a range of 10 kHz to 3 GHz and a gain of 32 dB.
- An SMA male to male adapter, if the SMA connectors of the transformer and the amplifier are both
  female, as on our amplifier and our earlier pickup.
- A USB-C cable, and a USB hub that does not feed the USB-serial adapter. When we plugged the
  amplifier into the adapter's own hub, the chip reset 3 times out of 6.

On the board, change only R1, and leave the kit's capacitors where they are. The runs that we print
come from a board with only C1 after R5. An earlier pickup of ours, with its amplifier and earlier
programs of ours, also gave the password and the key on a board with all the kit's capacitors. We
have no run of the pickup without its amplifier on such a board. Put no jumper on JP2, JP8 or JP9,
as "Build the board" says. The rfsnitch PCB has its own 10 Ω shunt, and three jumper wires join it
to JP2 ("The rfsnitch PCB").

The transformer has two coils: the primary goes across the shunt, and the secondary goes to the SMA
connector. The transformer's pins are numbered 1 to 6, and the round dot on its top is at pin 6.
This is where each one goes ("Build the pickup" joins them step by step, with photos and drawings):

| Pin | Goes to |
|---|---|
| 4, one end of the primary | The supply's end of the shunt, through the 100 nF capacitor |
| 6, the other end of the primary | The chip's end of the shunt |
| 3, one end of the secondary | The SMA connector's center pin, at its back |
| 1, the other end of the secondary | The SMA connector's shell |
| 2, the middle of the secondary, and 5 | Nothing |

With the round dot at the top left, the transformer's pins are as on the left of the drawing. On the
right you see them from below:

![The transformer's six pins from above and from below](docs/img/concept_pins.png)

Joined this way, the traces show the chip's work as peaks, through our amplifier and without it: we
call that the right way round. With pin 4 on the chip's side and pin 6 on the supply's they show
dips, and both attacks work either way. The capacitor can go at pin 6 in place of pin 4.

### Build the pickup

This is the simplest pickup to make, our earlier one: an eight-pin socket for chips, the
transformer, an SMA connector, the 100 nF capacitor and two thin insulated wires. Build it on the
table, and solder it to the board at the end. Wear your safety glasses from the first step to the
last: you solder, and you cut legs that fly off.

The first photo shows ours on another Notduino, soldered across R1, its 10 Ω shunt: the blue
resistor with R1 printed next to it. Thin wires join the shunt's two ends to the transformer, the
white block in the socket. The red crosses mark three jumpers of ours: on JP2, on JP8 and on JP3,
the header by the chip that brings out PC0 to PC5 and GND. Leave yours off.

<p align="center">
  <img src="docs/img/pickup_on_board.jpg" height="300" alt="An earlier pickup across R1, with red crosses on three jumpers">
  <img src="docs/img/pickup_on_board_drawn.png" height="300" alt="The earlier pickup, drawn">
</p>
<p align="center">
  <img src="docs/img/pickup_loose.jpg" width="720" alt="The earlier pickup from below, with its parts named">
</p>
<p align="center">
  <img src="docs/img/pickup_below_drawn.png" height="300" alt="The earlier pickup's pins, drawn">
</p>

The photo in the middle row shows that earlier pickup off the board, from below. We give each leg of
the socket the number of the transformer's pin that plugs into it. The 100 nF C0G capacitor lies
across the socket: one end is on leg 4, and the other on the wire to the shunt. The bottom drawing
shows the same side. It keeps the legs in their places and simplifies the wires and the capacitor's
place. The drawing next to the photo of the board places each part by what it joins, and neither
drawing is to scale. In the photo from below the capacitor's wire passes close to the SMA
connector's center pin. Place your capacitor and its wire as the bottom drawing does, on the side
away from the SMA connector.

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
   transformer on the six holes away from the notch. The round dot on its top marks pin 6. Ignore
   the + near it. The dot goes at the end away from the notch, on the side away from the SMA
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

8. Take R1 out as "Take a part out" says: cut it off, then pull out one leg at a time, never before
   its solder melts. Clear the two holes with the desoldering braid, and solder a 10 Ω resistor in
   its place.
9. Find the leg of R1 that reads close to 0 Ω to the T.VCC test point: that is the chip's end.
   Solder the wire of leg 6 to that leg, on top of the board as in the photo, and the capacitor's
   wire to R1's other leg. If you swap them, the trace turns upside down and both attacks still
   work.
10. Measure again. R1 should read about 10 Ω from end to end. Leg 6 should read close to 0 Ω to
    T.VCC, and the end of the capacitor that has the wire close to 0 Ω to R1's other leg. Then
    measure from each leg of R1 to the SMA connector's shell: it should read nothing. Any low
    reading there, even one that climbs, is a contact to find before you go on.

Next, join the cables as "Wire it" says.

### Wire it

Start with the pickup on the board ("Build the pickup") and all the USB cables unplugged. The serial
adapter's wires stay where they are. The drawing in "The pickup with no amplifier" shows the parts
joined, and the one at the start of "The pickup: a transformer and a capacitor" shows them with the
amplifier. These steps are left:

1. Put the trigger probe back: its ground clip on GND, then its hook on T.TRIG.
2. Put the 50 Ω terminator on channel 1.
3. Only two thin wires hold the pickup, so hold its connector still with your fingers while you
   screw or push something onto it. With no amplifier, run the coax cable from the terminator to the
   transformer's SMA connector. With the amplifier, screw the amplifier's input onto that connector,
   through an SMA male to male adapter if both are female, and run the cable from its output to the
   terminator. Then push the USB-C cable into the amplifier, with the cable's other end still
   unplugged.
4. Tape each cable to the table, so that it does not pull on the pickup.
5. Bend the pickup's two wires until nothing else touches the board: keep the socket's legs, the SMA
   connector and all that hangs from it off the board. The connector, the metal that hangs from it
   and legs 1, 2 and 3 become the oscilloscope's ground, and on anything but GND they make a short
   circuit.

The table has every wire, the lessons' too. On the Notduino, the pins come from its schematic [1]:

| From | To |
|---|---|
| The trigger probe's ground clip, with the probe in the oscilloscope's EXT input | GND |
| The trigger probe's tip | PC0: the pin marked 0 on JP3, or the T.TRIG test point (A0 on an Arduino) |
| The USB-serial adapter's TX | JP4 pin 4, RXD, the chip's RX |
| The adapter's RX | JP4 pin 3, TXD, the chip's TX |
| The adapter's GND | JP4 pin 1, GND |
| The adapter's DTR | JP4 pin 5, RST, the chip's RESET |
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
pins 1 and 2. On a kit built as NewAE ships it, the reading can start low and climb while the
meter's small current fills C6, 220 µF between R1's supply end and GND. After a few seconds, neither
leg may read close to 0 Ω.

If one still does, there is a short circuit: find it before you plug anything in. Take the coax
cable off, and do step 10 of "Build the pickup" again. If that step finds nothing, look for solder
that joins R1's joints to the pads next to them. See that legs 4 and 6, the capacitor and the bare
ends of the two wires touch nothing else on the board, and that the trigger probe's ground clip
touches only GND. If you have to solder, take the trigger probe off the board first. Then join
everything again and repeat the check.

With the amplifier, plug in the other end of its USB-C cable only once the amplifier is screwed onto
the transformer's SMA connector and the coax cable onto its output. Never connect or disconnect
either while the amplifier has power: its seller forbids it.

The trigger probe stays as in the lessons: its ground clip on GND only ("The oscilloscope's ground"
says why) and its switch at 1X. If you leave it at 10X by mistake, the oscilloscope still triggers.

Then plug the USB cables in. With the firmware running, T.VCC should read between 3.0 V and 3.3 V
("The probes" says how to read it, and what to do if it does not).

Each way to measure has its own options and its own rule for the 50 Ω terminator. The first table of
"The setups side by side" lists them: look at it each time you change what goes to channel 1. With
the 10X probe, add `--low-pass` too, as in the lessons.

Now run the commands of "The pickup with no amplifier" or, with the amplifier, those of "The SPA
through the pickup". "The pickup's bench" comes first and shows ours: you can skip it. One rule from
it is for every pickup: use yours only on boards at 3.3 V or 5 V that a PC powers by USB, on the
Notduino only at 3.3 V, and never inside anything that plugs into a wall socket.

### The pickup's bench

The photos below show our bench, and yours needs less: no red clip if you soldered the pickup at R1,
no amplifier if you left it out, no LED and no Bus Pirate 6, the USB tool that blinks it (number 7
below). The drawing at the start of "The pickup: a transformer and a capacitor" shows how our parts
join, from the chip's current to the screen.

A red cross in a photo marks a jumper or a loose wire of ours: leave yours off. With nothing plugged
into the board's own SMA connectors, X1 and X2, or into its 20-pin connector, our jumpers on JP2,
JP8 and JP9 do nothing, and "Build the board" says what each position joins.

<p align="center">
  <img src="docs/img/bench_overview.jpg" width="720" alt="Our whole bench from above, with the numbers 1 to 7 of the list below">
</p>
<p align="center">
  <img src="docs/img/bench_closeup.jpg" height="400" alt="The target board and the Bus Pirate 6, with red crosses on a jumper and on the end of the orange wire">
  <img src="docs/img/bench_lna.jpg" height="400" alt="The amplifier on the transformer, with red crosses on the jumpers of JP8 and JP9 and on the end of the orange wire">
</p>

The numbers are those of the first photo:

1. The oscilloscope, a Siglent SDS1202X-E [11]. The amplifier's output goes into its channel 1,
   through the small black block (a 50 Ω terminator), and the trigger probe into EXT. A USB cable at
   the back goes to the PC, which sets up the oscilloscope and reads every capture. The
   oscilloscope's screen shows the trigger menu: it takes a capture when the signal at EXT rises
   (Source EXT, Slope Rising). spa.py and cpa.py set channel 1 (or the channel that `--channel`
   names), the time scale and the trigger themselves, and turn the other channel off.
2. The purple board is the target, our third Notduino [1]. Its long black chip is an ATmega328P [9],
   with an 8 MHz crystal next to it. It runs at 3.3 V and holds the password. The runs below are
   from our fourth board, which takes the pickup in R1's place too.
3. The pickup, our name for the transformer (the white block) with its 100 nF capacitor, and the
   shunt, a 10 Ω resistor. In our plug-in pickup all three are one part, held together by epoxy, a
   glue that sets hard, and that part goes in R1's place. A clip brings the board's VCC to one end
   of its shunt, and the other end feeds the chip's VCC pin ("Our pickup"). On a Notduino built from
   NewAE's kit, the shunt is a resistor soldered at R1, and the pickup is soldered across it ("Build
   the pickup"). In both, the current into the chip's VCC pin goes through the shunt.
4. The small green board is the amplifier, the LNA. In the first photo you see only its edge. Its
   input is on the transformer's SMA connector, and it makes the transformer's tiny signal bigger. A
   USB-C cable powers it, and the coax cable takes its output to channel 1.
5. The black probe is the trigger. It goes from the chip's pin PC0 to the oscilloscope's EXT input,
   with its ground clip on GND.
6. The colored wires go to a USB-serial adapter ("Wire it" says where each goes). The PC talks to
   the chip through it, and it also powers the board at 3.3 V. Two of the wires stay unconnected. In
   the photos the end of the orange one lies on the board: keep yours off the board.
7. The box with the screen is the Bus Pirate 6 [33]. It blinks a red LED on the board's supply, to
   make noise on purpose. The LED's long leg (the anode) goes to the board's VCC before the shunt,
   on the end the clip holds, and its short leg to the Bus Pirate's pin IO7. The Bus Pirate's GND
   goes to the board's GND. The attacks need neither: the Bus Pirate and the LED are only for "Noise
   on purpose: the LED".

In the photos the pickup's two leads are swapped, so the oscilloscope shows the chip's work as dips,
as it does with the probe. In the runs below the pickup is joined as "What the pickup needs" says,
so our traces through it show peaks. Both work: spa.py compares traces with each other, and cpa.py's
statistics ignore the sign.

#### Our pickup

There are two ways to put a hand-made pickup on the board. Make yours the first way:

| | Soldered across R1 | Plugged into R1's place, like ours |
|---|---|---|
| Who it is for | You, on the board of the lessons | Us: it comes out, so that we can swap pickups and shunts |
| What is in it | The transformer and the 100 nF capacitor | The same, and a 10 Ω shunt of its own, held together by epoxy |
| R1's place | A 10 Ω resistor stays soldered there | Empty, with receptacles, small sockets that take a part's leads |
| How the chip gets its supply | Through R1, as always | Through the shunt inside the pickup |
| Where it is | "Build the pickup" | The steps below, and the photos right after them |

Never plug a pickup with no shunt of its own into R1's empty place: its capacitor stops the steady
current, and the chip's VCC pin would get no supply.

Use a pickup only on low-voltage boards, at 3.3 V or 5 V, powered through a USB port of a PC,
straight or through a USB hub. Never use one inside anything that plugs into a wall socket ("A
differential probe, and the pickup", "Good habits"). On the Notduino, run it only at 3.3 V ("The
pickup with no amplifier"). Before you try one on a board that is not a Notduino, read "Real
targets".

If you soldered yours, go on to "The pickup with no amplifier": the folded part is only about ours.

<details>
<summary>Our plug-in pickup: how it goes in and comes out, and its photos</summary>

Our pickup's transformer, a T1-1T-X65+, has a white case. The capacitor and the shunt are in the
epoxy, on the side of that case where the transformer's pins come out. In the bench photos the
pickup is the small block under the amplifier's input: look for the white case and the SMA
connector. The pickup has two leads:

- One goes into the R1 receptacle that is joined to T.VCC and to the chip's VCC pin.
- The other is at the capacitor's end of the shunt, and brings the supply in. A clip holds it, and a
  red wire joins the clip to JP2's pin 1, R1's supply end. R1's other receptacle is the same point
  as JP2's pin 1, and it stays empty.

We soldered this pickup by hand as a rough prototype, before we had our own printed circuit board
("The rfsnitch PCB").

To put in a plug-in pickup like ours:

1. Unplug all the USB cables ("Wire it"). Take the 10X probe off the board and its plug off
   channel 1.
2. Take every jumper off JP2. One on pins 1 and 2 joins the shunt's two ends, and one on pins 2 and
   4 puts the chip's supply on X1 and X2 ("Build the board"). Then take the shunt out of R1's place.
   Set the multimeter to ohms, put one lead on the T.VCC test point, and touch each of R1's two
   receptacles with the other. The one that reads close to 0 Ω is on the chip's side. Plug the
   pickup into it, by the lead that is not at the capacitor's end.
3. Find JP2's pin 1: of JP2's pins, only pin 1 reads close to 0 Ω to R1's other receptacle, which
   stays empty. On a board with C6, JP2's GND pins can also read low at first, then climb. Put the
   red wire on pin 1, and the clip on the pickup's other lead, at the capacitor's end.
4. Screw the amplifier's input onto the transformer's SMA connector, never onto X1 or X2. Ours has
   SMA adapters between the two, as the photos below show. Run the coax cable from the amplifier's
   output to channel 1, through the 50 Ω terminator ("Wire it"). With no amplifier, run it from the
   transformer's SMA connector. Keep the adapters, the amplifier and the cable away from the clip
   and the board. Tape the coax cable and the amplifier's USB-C cable to the table ("Good habits"),
   so that they do not pull the pickup out of its receptacle.
5. Check that R1's empty receptacle reads about 10 Ω to T.VCC: the red wire and the pickup's shunt.
   Any other reading means a wire in the wrong place or a fault in the pickup.
6. Check for a short circuit. Put one lead of the multimeter on the shell of the transformer's SMA
   connector. Put the other on R1's empty receptacle, then on T.VCC. A reading can start low because
   of a capacitor on the supply ("Wire it"). After a few seconds, neither may read close to 0 Ω. If
   one does, some metal at the board's VCC touches the shell or GND, or the pickup has a fault
   inside. Find it before you plug anything in: that shell becomes the oscilloscope's ground, and
   the trigger probe's ground clip joins it to GND.
7. Plug the USB cables back in. With the firmware running, the multimeter on DC volts and its black
   lead on GND, T.VCC should read between 3.0 V and 3.3 V ("The probes" says what to do if it does
   not).

To take it out:

1. Unplug all the USB cables.
2. Unscrew the amplifier, or the coax cable if there is no amplifier, from the transformer's SMA
   connector.
3. Take the red wire off JP2, and the pickup out of R1's place.
4. Put a shunt back in R1's place: with that place empty, the chip's VCC pin gets no supply
   ("Plug-in shunts").

If the pickup comes out of its receptacle while the board has power, as ours once did, unplug the
serial adapter at once. Then put the pickup back with the steps above.

Keep these parts off the board, and off the clip, which is at the board's VCC: the transformer's SMA
connector, the SMA adapters and the amplifier. Their metal shells and the amplifier's ground become
the oscilloscope's ground. The center pin of the transformer's SMA connector counts too, because the
secondary, a coil of about 0.2 Ω ("The coil"), joins it to the shell. If any of this metal touches a
point other than GND, it makes a short circuit ("A ground clip goes only on GND").

<p align="center">
  <img src="docs/img/pickup_plugged_in.jpg" height="340" alt="Our plug-in pickup on the board, with red crosses on two jumpers">
  <img src="docs/img/pickup_plugged_in_drawn.png" height="340" alt="How it plugs in, drawn">
</p>
<p align="center">
  <img src="docs/img/pickup_now.jpg" height="260" alt="Our pickup: the bare lead goes into R1's receptacle on the chip's side, the red wire to JP2's pin 1">
  <img src="docs/img/pickup_epoxy_drawn.png" height="260" alt="The plug-in pickup, drawn">
</p>

At the top, the pickup on our third board, the amplifier above it, and the red clip on one of its
leads. The red crosses mark two jumpers of ours: leave yours off. Below, the pickup off the board,
with SMA adapters on the transformer's SMA connector. Its bare lead goes into R1's receptacle on the
chip's side. The green clip holds the lead that takes the supply, and its red wire goes to JP2's
pin 1. The drawing beside it shows the transformer as its core and its two coils; the epoxy covers
the shunt, the capacitor and the joints. As in the drawing, the capacitor is at the end of the shunt
that takes the supply.

</details>

### The pickup with no amplifier

Start with this one: it needs the fewest parts. This is how they join:

![The pickup's bench with no amplifier: the coax cable goes from the transformer to channel 1](docs/img/setup_pickup_alone.png)

On the Notduino, use a pickup like ours only at 3.3 V and 8 MHz, as in the lessons. At 5 V ours went
past a limit of the chip's data sheet, and past it the chip may be damaged ("What changes").

Start with everything joined, checked and plugged in, as "Wire it" says. The signal is small, so ask
for a finer scale, 0.02 V a division. The first command needs the password firmware on the chip, and
the second one the AES firmware ("Load the firmware", "Load the AES firmware"). From the `rfsnitch`
folder:

```
venv\Scripts\python spa.py --port COM5 --volts-per-div 0.02
venv\Scripts\python cpa.py --port COM5 --volts-per-div 0.02
```

"The SPA through the pickup" shows a whole run. The first `auto offset` line that spa.py prints is
the first check of your pickup. At 8 MHz our signal went from about -0.02 V to +0.05 V, with the
larger peaks positive. They are negative if your transformer is connected the other way round, and
that works too. If your signal spans only a few millivolts, the list in "The SPA through the pickup"
says what to check.

The commands leave `--low-pass` out, because it gained nothing here. On our fourth board spa.py with
this pickup found the password at M = 1, with the option and without it. cpa.py needed medians of
150 to 200 captures for the key without the option, and 150 to 225 with it ("The setups side by
side").

### The SPA through the pickup

Your bench is now the one of "Wire it": the pickup at R1, the coax cable on channel 1 through the
50 Ω terminator, the trigger probe on T.TRIG, no 10X probe, and the USB cables plugged in. After the
CPA lesson the chip holds the AES firmware, so load the password firmware first ("Load the
firmware"). The command is the one of the SPA lesson, run from the `rfsnitch` folder, but without
`--probe` and without `--low-pass`.

With no amplifier, add `--volts-per-div 0.02`. If you have run this command in "The pickup with no
amplifier", skip it and compare your run with ours, below it:

```
venv\Scripts\python spa.py --port COM5 --volts-per-div 0.02
```

This is a real run on our fourth board:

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

This is a real run on the bench of "The pickup's bench":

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

In both runs every character won at the first try, at M = 1, so each run took 271 captures, the
fewest that spa.py can take for this password. The lesson's run, through the 10X probe on our first
board, took 963 and went up to M = 4 ("Run the SPA yourself"). In each position line, the first
sigma says how far the winner is above the others: 34.4 to 55.1 here, and spa.py asks for more than
5. If M stays at 1 in your run too, your pickup works.

In both runs the red LED that we use to make noise on the board's supply was off ("Noise on purpose:
the LED"). Seven minutes after the second run, with the LED blinking 100,000 times a second, the
same command found the password at M = 1 too, in 40 s, with the winners at 14.5 to 19.7 sigma.

If it does not work through the pickup, look first at the two `auto offset` lines. In the first
line, the two numbers after `probe at +0 V:` are the lowest and the highest point of the signal. In
spa.py's runs on our fourth board at 8 MHz they were about 1.4 V apart with the amplifier, and 61 mV
to 73 mV apart without it. Through the rfsnitch PCB, with no amplifier, they were 68 mV to 94 mV
apart. The second line, the one with the window, ends with a warning when something looks wrong. If
the rfsnitch PCB feeds your chip, always unplug the serial adapter before the PCB, and plug the PCB
back in first.

- If the second line warns that the traces span only a few codes, the signal is too small for the
  scale. With no amplifier, check that you gave `--volts-per-div 0.02`. With the amplifier, check
  that both ends of its USB-C cable are in: if the one in the amplifier is loose, unplug all the USB
  cables, push it in, plug them back in and run again. If the warning stays, unplug all the USB
  cables, check both ends of the coax cable, take it off, and do step 10 of "Build the pickup" again
  with the multimeter. Then put the cable back on, check for a short circuit as "Wire it" says, plug
  the USB cables back in and run again. With the rfsnitch PCB, step 4 of its section takes the place
  of both checks with the multimeter ("The rfsnitch PCB").
- If spa.py's output mentions `a larger volts per division`, look at channel 1: the 50 Ω terminator
  must be on it ("The amplifier and the 50 Ω load"). If it is missing, unplug all the USB cables,
  put the terminator on, plug them back in and run again ("Wire it"). If it was already on, go up
  one step: with the amplifier `--volts-per-div 0.5`, one above the 0.2 that spa.py sets without
  `--probe`, and with no amplifier `--volts-per-div 0.05`. With the rfsnitch PCB and no terminator,
  go straight to `--volts-per-div 0.05`.
- If M keeps doubling, unplug all the USB cables. Check the coax cable, the terminator and the USB-C
  plug in the amplifier, then plug the USB cables back in and run again. In every run of this README
  through the transformer, with or without an amplifier, M stayed at 1.
- "Setup problems we met" has more of what went wrong on our bench.

We made the figures of the SPA lesson again through the pickup and its amplifier, from captures
taken in the minutes around the run with the amplifier. The attack is the same, and two things
change. The bursts show as peaks, where the probe shows dips. And the right characters are further
from the wrong ones: "d" scores 15.5 times the average wrong candidate, where it scores 7.0 through
the probe, and "dr" 15.7 times, where it scores 12.5 ("A score for each candidate", "The next
character"). The board, the shunt and the filters are not the lesson's either, so part of that
difference can come from them. The next figure shows the peaks. The noise of the LED and the other
figures are folded.

![One capture of the attempt "0"](docs/img/spa_1_one_capture.png)

This is one capture while the chip checks a wrong password, "0". It swings around 0 V because only
the changes in the shunt's voltage get through. More current makes a peak here, because our
transformer is connected the right way round ("What the pickup needs"). The SPA works either way: it
only compares traces with each other. At the oscilloscope the chip's pattern is about 1,400 mV tall,
and 7.5 mV through the lessons' probe, which divides it by 10 ("What the probe sees" has both in one
figure). With no amplifier the signal is 21 to 22 times smaller ("The setups side by side"): the
amplifier is at its limit here, so it gives less than the 32 times that we measured ("The amplifier
and the 50 Ω load").

<details>
<summary>The noise of a blinking LED, through the pickup and its amplifier</summary>

In the next figure the LED was blinking at 100 kHz, to show its noise.

![Noise: the LED on the same supply](docs/img/spa_2_noise.png)

The top trace is the noisiest of 64 captures with the LED blinking. The middle one is the average of
the 64. The two look alike, because the noise is small next to the chip's bursts. The bottom one is
the top minus the middle, drawn larger. What is left is the noise, and one peak near 7 µs. We think
that the chip starts to send its answer there ("Noise, and why we average").

At each dotted line the LED switches, and the noise steps up or down by about 50 mV to 60 mV at the
oscilloscope. Through the 10X probe, on our second board, the same kind of LED made mountains: T.VCC
climbed for 5 µs and fell for 5 µs ("What the LED does"). Through the pickup it makes steps.

The steps come from the chip's own charge. While the LED is dark the supply climbs, a little extra
current comes in through the shunt, and the trace is higher for 5 µs. While the LED is lit the
supply falls, less current comes in, and the trace is lower for 5 µs. "The LED's mountains through
the CW501" says why, with a figure of the mountains and such steps one above the other.

The LED does not know when the chip works, so its steps fall at a different place in each capture,
while the chip's pattern stays in the same place. Each capture with the LED was 30 mV to 42 mV rms
away from the average. With the LED off a capture was 12 mV to 27 mV away. With the LED blinking,
the noise left in the average of the 64 was about 5 mV rms.

The LED blinks 100,000 times a second, so it steps every 5 µs and stays the same in between: that is
slow. So the high-pass filter can take away the slow part and keep the fast part. The upper pair of
panels in the figure of "The filter" shows the noise of this same capture, before and after: the
steps are gone. The thin spikes at each switch and the peak near 7 µs are fast, so the high-pass
filter keeps them. After the high-pass filter, each capture with the LED was 17 mV to 30 mV rms away
from the average, instead of 30 mV to 42 mV.

</details>

Leave `--low-pass` off with the pickup and its amplifier. In the lessons it takes out the radio that
the probe's long ground clip picks up: 2.83 mV rms of it, with a signal of about 75 mV ("What the
probe sees"). Through the pickup and its amplifier the radio is much smaller next to the signal:
9.5 mV and 11.3 mV rms in two sets of captures ("Radio, and power-on"), with a signal of about
1,400 mV.

On the day of the run with the amplifier we ran spa.py 16 times with this setup, with the option and
without it, with the LED off and blinking. Every run took 271 captures, the fewest it can take, so
the option had nothing to save. cpa.py gained nothing from it either ("The setups side by side").

<details>
<summary>The other figures of the SPA lesson, through the pickup and its amplifier</summary>

In the 64 captures behind the figure of "Lining up the captures", the shifts spread over 2.4 ns,
with a standard deviation of 0.6 ns. From 4 µs before the trigger to 24 µs after it, the median
capture was 12.6 mV rms away from the average after it was lined up, instead of 16.6 mV.

Through the pickup too, the lines of the right and the wrong first character separate at 3.5 µs, the
wrong candidates stay near the reference, and each right character shows up 1.25 µs after the one
before:

![A wrong and the right first character](docs/img/spa_5_two_attempts.png)

![Each candidate minus the reference](docs/img/spa_6_subtract.png)

![The score of each candidate, first character](docs/img/spa_7_scores_first.png)

"d" scores 15.5 times the average wrong candidate: the figure divides each score by that average, so
15.5 is a ratio.

![The score of each candidate, second character](docs/img/spa_8_scores_second.png)

"dr" wins, at 15.7 times the average wrong one.

![Each right character](docs/img/spa_9_each_character.png)

</details>

### The CPA through the pickup

The bench stays as it was for the SPA. Load the AES firmware ("Load the AES firmware"). Then, with
no amplifier, from the `rfsnitch` folder:

```
venv\Scripts\python cpa.py --port COM5 --volts-per-div 0.02
```

On our fourth board the key then needed medians of 150 to 200 captures ("The setups side by side").
With the amplifier, leave `--volts-per-div` out, as for spa.py.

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

Two of the CPA lesson's figures show what the pickup changes. They are from three sets of 1,000
captures, taken through the pickup and its amplifier in the minutes after the run above, two with
the LED off and one with it blinking at 100 kHz. The other figures are folded at the end of this
section.

![The power follows the data](docs/img/cpa_2_power_follows_data.png)

Each gray dot is one of the 1,000 captures of the first set with the LED off, read at 31.52 µs,
while the trace climbs to a peak. Each 1 bit lifts the trace by about 15 mV. Inside a column the
dots spread around their average with a standard deviation of 13.4 mV, a little less than the step
of one bit. Through the probe the step was 1.4 mV and the spread 2.8 mV, twice the step ("The power
follows the data"). The bigger the step is next to the spread, the larger r comes out, and the fewer
captures the attack needs: the right guess of key byte 0 reaches |r| = 0.85 here, and it reached
0.59 through the probe. The line climbs here because more current makes a higher peak. Through the
probe it makes a deeper dip, so there the line goes down.

![How many captures it takes](docs/img/cpa_6_how_many.png)

As in "How many captures", we ran cpa.py's attack 20 times on each of the three sets, each time with
the captures in a new random order. Each line of the figure is the average, over the 20 orders, of
how many key bytes were right. On the solid lines, with 100 captures, about 15 of the 16 were right
with the LED off, and about 14 with it blinking.

This is how many captures cpa.py needed for the whole key: the median of the 20 orders and, in
parentheses, the lowest and the highest.

| Set of 1,000 captures | Lined up and filtered, as cpa.py does | Not lined up and not filtered, with `--raw` |
|---|---|---|
| LED off, first set | 150 (100 to 300) | 300 (150 to 550) |
| LED off, second set | 200 (100 to 250) | 350 (150 to 650) |
| LED blinking | 325 (150 to 600) | 500 (250 to 950) |

Up to half of the orders needed more than the median, so at that number of captures the line of the
figure is still a little under 16. Through the 10X probe, the lesson's two sets needed 300 each,
with `--low-pass`. The dashed lines of the figure are the first set with the LED off and the set
with it blinking, not lined up and not filtered. Lining the captures up and filtering them saved 150
to 175 captures in each set. The LED's noise is mostly slow, and the high-pass filter takes most of
it away ("The filter").

A new run brings new noise, so it can need more captures than any of these 20 orders, or fewer. The
same day, through the same pickup and amplifier, we made eight more cpa.py runs of 1,000 captures,
four with the LED blinking and four with it off. All of them needed medians of 150 to 250 ("The
setups side by side").

<details>
<summary>The other figures of the CPA lesson, through the pickup and its amplifier, and the wrong guesses that come close</summary>

![One capture of the encryption](docs/img/cpa_1_one_capture.png)

![The correlation of each guess](docs/img/cpa_3_correlation.png)

The right guess reaches +0.85 at 31.52 µs; right after the peak, the trace swings back down, and
there, at 31.60 µs, the right guess reaches -0.62. It reaches +0.77 again at 50.06 µs. The 255 wrong
guesses stay within about 0.28 of zero, and with the 100 traces of the run above the best wrong
guess of byte 0 reached 0.481.

![The largest |r| of each guess](docs/img/cpa_4_guesses.png)

For byte 0 the right guess, 0x64, reaches 0.85, and the best wrong guess, 0xD6, 0.28.

<details>
<summary>For the curious: the XOR before the S-box, and the wrong guesses that come close there</summary>

cpa.py attacks the byte after the S-box, so you can skip this. The XOR before the S-box ("Why after
the S-box") reaches |r| = 0.964 at 8.54 µs for the right guess, and the guess with every bit flipped
gets the same. A guess one bit away gets 0.69 to 0.86. Some guesses further away come close too, at
other moments, each tied with its own flipped guess:

| Guess | Its largest \|r\| | When | The fixed byte we think it comes from |
|---|---|---|---|
| 0x30 | 0.963 | 8.30 µs | 0x54, the end of key byte 0's address: 0x64 XOR 0x54 is 0x30 |
| 0x02 | 0.92 | 8.05 µs | 0x02, the start of both addresses |
| 0x55 | 0.90 | 9.14 µs | 0x55, the end of key byte 1's address |

An address is the number of a place in the chip's memory. The chip reads key byte 0 from 0x0254 and
key byte 1 from 0x0255. We think that a byte of an address, which never changes, takes turns on the
same wires with plaintext[0] or, for 0x30, with the result of the XOR. The current then follows the
number of bits in which the two differ, and one wrong guess predicts exactly that number. Brier et
al. describe such guesses for this same step of AES [6]. For plaintext bytes 1 and 2, the guess that
stands out while the chip reads the next key byte is 0x56 and then 0x57, one address further each
time.

</details>

![When each byte leaks](docs/img/cpa_5_each_byte.png)

The peaks run from 0.37 for byte 1 to 0.88 for byte 14. Cut at 44 µs, right after the lookups, the
same captures gave no key: bytes 3, 7, 11 and 15 were still wrong. Byte 1 leaks least: with all
1,000 captures, its right guess reaches 0.37, and the best wrong guess 0.28.

![The place of the right guess](docs/img/cpa_7_pge.png)

This figure is made like the one in "The place of the right guess", which counts how many wrong
guesses are ahead of the right one. It follows the 16 key bytes in the first set with the LED off
and in the set with the LED blinking. With 10 captures the attack still knows nothing: the right
guesses are anywhere in the list. Their places average 138.5 with the LED off and 125.7 with the LED
blinking, and random guesses would average 127.5, halfway between places 0 and 255. Byte 1 is the
slowest in both sets. With the LED off, it is at 0 from 300 captures on. With the LED blinking it
reaches 0 at 450, slips back to place 1 at 500, too little to see in the figure, and is at 0 again
from 550 on.

</details>

### What the pickup changed

You have now seen both attacks twice. This is what our bench gave each time, with no LED blinking:

| | 10X probe on the first board, 51 Ω shunt | Pickup and amplifier on the fourth board, 10 Ω shunt |
|---|---|---|
| Height of the chip's pattern at the oscilloscope | 7.5 mV | about 1,400 mV |
| That height divided by the noise of a typical capture | about 22 | about 74 |
| Password: captures in the run shown | 963, with `--low-pass` | 271, the fewest possible |
| Key: traces in the run shown | 300, with `--low-pass` | 100 |
| Key: median captures, two sets | 300 and 300, with `--low-pass` | 150 and 200 |

The first two rows are from captures without the low-pass filter. There the probe is behind for two
reasons: it divides the signal by 10 before the oscilloscope adds its own noise, and its long ground
clip picks up radio ("What the probe sees"). In the other rows the probe's runs used `--low-pass`,
which had already taken most of that radio out. The two benches also differ in their board and their
shunt, so this table does not say how much comes from the pickup itself. "The setups side by side"
compares eight setups on one board, all with a 10 Ω shunt: there the pickup did as well with no
amplifier as with it.

## The rfsnitch PCB

Our PCB, a printed circuit board, is the pickup already soldered: a 10 Ω shunt, the 100 nF
capacitor, the T1-1T-X65+ transformer and an SMA connector. It takes R1's place in the wire that
feeds the chip. It can feed the chip too: its USB plug brings 5 V to four regulators, parts that
turn one voltage into a lower, steady one. If you got one at our talk, do both lessons first.

Hold the PCB with its parts toward you and its USB plug at the top. The printed names mean:

| Printed | What it is |
|---|---|
| PWR | A light, on while the USB's 5 V reaches the regulators. The two small jumpers near the plug are in the path of that 5 V, so leave both on |
| 1v8, 2v5, 3v3, 5v | The four rows of the big header, the eight pins at the right edge, in this order from the top: 1.8 V, 2.5 V, 3.3 V and about 5 V. The left pin of each row is a regulator's output. The same names are printed again next to the regulators. With the Notduino use only 3v3: on 1v8 and 2v5 its chip stays in reset ("The shunt's size"), and a pickup on it is for 3.3 V only ("The pickup with no amplifier") |
| VSHUNT | The right column of the big header: four pins joined together, the supply's end of the shunt. A jumper across a row feeds the shunt from that row's regulator |
| GND | Three pins under the big header, and two beside the USB plug |
| LDO_ON, LDO | Three pins near the left edge, and a light. LDO is the name of this kind of regulator. A jumper on the two left pins turns on the four regulators, and the light with them. With no jumper there, or with it on the two right pins, they are off |
| SEC, PRIM | The transformer's socket. If the transformer comes out, its round dot goes back at the printed dot, at the bottom left |
| SHUNT, G | The shunt is the flat part between the transformer and the three places for wires at the bottom. Its left end is the chip's end, and the left place joins it. The middle place joins nothing, and the right one, next to the G, is GND |
| CAPS ON | Three holes, and places for more capacitors, all left empty, as are the two circles with a +. If your PCB has pins in the holes, put no jumper on them |
| v1, SKAYARA | The PCB's version, and the nickname of one of rfsnitch's two authors |

You need three jumper wires, female to female, and the coax cable of "What the pickup needs", but no
amplifier and no 50 Ω terminator: our first runs with the PCB had neither. First read the rules at
the end of this section. In the simplest way the serial adapter feeds the chip, as in the lessons:

1. Unplug every USB cable. Take both probes off the Notduino, the tip first, then the ground clip.
   Take the 10X probe's plug, or a terminator, off channel 1, and any jumper off JP2.
2. Take R1, the shunt, out as "Take a part out" says, with any pickup that is soldered to it, and
   leave its place empty. R5 is 51 Ω too, but it stays, and so do the capacitors.
3. Join the PCB to JP2 with the three wires. With R1's place above JP2, pin 1 is at the top left,
   pin 2 at the top right, and 5 and 6 at the bottom ("Build the board" has a drawing):
   - The top VSHUNT pin to JP2 pin 1, the supply's end of R1's place.
   - The left place at the bottom, the one farthest from the G, to JP2 pin 2, the chip's end. If it
     is a hole with no pin, cut one end off the wire, bare the copper there and solder it in.
   - A GND pin under the big header to JP2 pin 5 or 6, GND.
4. Check the wires with the multimeter on ohms: with two of them swapped, the current can go through
   the chip backwards. From one of R1's empty holes to the other it should read about 10 Ω, the
   PCB's shunt. T.VCC should read close to 0 Ω to the left end of that shunt: about 10 Ω there means
   two swapped wires. The GND test point should read close to 0 Ω to a GND pin of the PCB. From that
   test point to each end of the shunt, the reading can start low, but it must climb, as in "Wire
   it".
5. Put the trigger probe back: ground clip on GND, then hook on T.TRIG. Run the coax cable from the
   PCB's SMA connector to channel 1. Tape both boards down, apart, on wood or cardboard.
6. Leave the PCB's USB plug out, and take any jumper off the big header. Plug the oscilloscope and
   the adapter back into the PC. With the multimeter back on DC volts, T.VCC should read between
   3.0 V and 3.3 V ("The probes"). If it reads less, unplug the adapter at once and look for a loose
   wire, or a jumper on that header.

Feeding the chip from the PCB is optional, and needs a third USB port and a USB extension cable:
ours was half a meter long. spa.py took 271 captures both ways, but we have no recorded run as in
step 7, with R5 in and the VCC wire off. Do steps 1 to 5. Then, in place of step 6 and with every
USB cable unplugged:

7. Take only the adapter's VCC wire off JP4 pin 2, and keep its end away from both boards.
8. Put one jumper across the row 3v3 of the big header, and another on LDO_ON's two left pins. The
   kit has two.
9. Plug in the PCB. The PC shows no new device: the plug takes only its 5 V. The PCB's PWR and LDO
   lights come on, and T.VCC should read about 3.3 V, with the multimeter back on DC volts. If it
   does not, unplug the PCB at once, look at the jumpers and do step 4 again.
10. Plug in the oscilloscope, then the adapter. To stop, unplug the adapter first: its signals push
    about 46 mA (simulated) into a pin of a chip with no supply. The data sheet allows 40 mA [9].

Both ways, spa.py needs the password firmware on the chip, and cpa.py the AES firmware ("Load the
firmware", "Load the AES firmware"). Both load with the PCB joined. "The SPA through the pickup"
shows a run with no amplifier, and what to check if yours fails. From the `rfsnitch` folder:

```
venv\Scripts\python spa.py --port COM5 --volts-per-div 0.02
venv\Scripts\python cpa.py --port COM5 --volts-per-div 0.02
```

We have tried two PCBs on our fourth board, at 8 MHz and 3.3 V, with no amplifier. spa.py found the
password in three runs of 271 captures, the fewest it can take: one with the adapter feeding the
chip, and one on the row 3v3 of each PCB. On that row of the second PCB, cpa.py found the key with
100 captures, and with 250 when we had added 220 µF from VSHUNT to GND, where the kit has C6. One
run of each does not tell us why. The first PCB fed the chip with R5 out. We have no recorded run on
a board with all the kit's capacitors.

These rules protect the chip, the PC and an amplifier:

- Never let two supplies feed the chip. Take the jumper off the big header before the adapter's VCC
  wire, a USBasp or another supply goes on the Notduino: current could go back through that jumper
  to the PCB's USB plug, and into a PC that is off.
- Never put a second jumper on the big header: the chip can get the higher of the two voltages.
- Unplug the adapter, then the PCB, before you move a probe, a wire or a jumper, and at once if a
  wire comes off. A jumper pushed on with the power on sends about 3 V to the SMA connector
  (simulated), which could harm an amplifier.
- If the chip stops answering while the PCB feeds it, unplug everything at once and do step 4 again:
  in a short circuit the PCB's PWR stays lit, and its shunt gets to about 120 °C (calculated).
- When you take the PCB off, solder a 51 Ω resistor at R1 before you plug anything in ("Plug-in
  shunts" says why). The kit has a spare one. Put the adapter's VCC wire back on JP4 pin 2 too, if
  you took it off in step 7: without it the chip has no supply.
- We have not tried it with an amplifier. With one, add an SMA male to male adapter and the
  terminator, leave `--volts-per-div` out, power it last and unplug it first.
- We have used it only with the Notduino. Like any pickup, it is only for low-voltage boards fed
  through a PC's USB port, never for anything that plugs into a wall socket ("Our pickup").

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
| avrdude says `unable to write flash (rc = -1)` | With the red LED of "Noise on purpose: the LED" blinking, "USB, supplies and the other devices". On a board where the shunt plugs in, "Parts in receptacles" |
| The chip sends nothing in miniterm, or a program says `no b'password'` or `no b'aes'` | "Check the chip" |
| `the target restarted`, or T.VCC under 3.0 V | "The probes". If only the oscilloscope reads it low, "Probe points and the trigger probe". On a board where parts plug in, also "Parts in receptacles" |
| `no trigger in`, or `at the end of the search` | "If spa.py does not find the password", then "Probe points and the trigger probe". `at the end of the search` also comes when the signal is weak: through the pickup or a coax cable, follow the next row too |
| `the traces span only` a few codes, or `a capture is flat` | "The probes": the hook may have lost T.VCC. Through the pickup, "The SPA through the pickup". With a coax cable, "Cables, the terminator and the amplifier" |
| `a larger volts per division` | "If spa.py does not find the password". Through the pickup, "The SPA through the pickup". With a coax cable, "Less noise: a ground spring or a coax cable" |
| M keeps doubling, or cpa.py's key `does not check out` at its last trace | "If spa.py does not find the password" or "If cpa.py does not find the key", then "More captures through the 10X probe". Through the pickup, "The SPA through the pickup" or "The CPA through the pickup" |
| `the scope stopped answering`, or `is the serial adapter still plugged in?` | "USB, supplies and the other devices" |

The first three sections are for every bench. The last two are for a coax cable, the pickup, and
boards where parts plug in. Our boards go by number ("Our boards, by number"): the first is the
board of the lessons, built as NewAE ships the kit, and we changed the others for our tests. In some
tests we add a red LED that blinks on the board's supply, to make noise on purpose, and a Bus
Pirate 6, a USB tool, drives it ("Noise on purpose: the LED"). You need neither for the lessons.

### Probe points and the trigger probe

- Channel 1's probe may be on the wrong point: read the name printed next to the point before each
  run. Close to T.VCC the board has a test point named T.TXD, the chip's serial output. If you
  soldered loops only where "Build the board" says, T.TXD has none to hook. On our fourth board our
  probe was on TXD three times in one morning. While the chip waits, TXD is near the supply's
  voltage, so we think the check in "Read T.VCC on the oscilloscope" does not show the mistake.
- The probe reads T.VCC lower than the multimeter does, and its reading keeps changing: the probe's
  hook may hold the metal badly. Unplug the serial adapter, hook the probe on again or move it to
  JP2's pin 2, plug the adapter back in and compare the two readings again ("The probes" says how to
  take both). JP2's pin 2 is the chip's end of R1, the same point of the circuit as T.VCC ("Build
  the board" has a drawing). A steady difference of one or two tenths of a volt can be an error of
  the oscilloscope itself. On our fourth board the probe read 2.40 V to 2.90 V at the T.VCC test
  point in six checks; between the checks we also pushed the plug-in parts all the way in. In one
  check the probe read 2.82 V where the multimeter read 3.026 V. On JP2's pin 2 the probe read
  3.024 V, and we measured there from then on.
- spa.py says `no trigger in` and a time, or stops with `at the end of the search`: first check the
  hook on T.VCC and the trigger probe, as "If spa.py does not find the password" says. If that does
  not solve it, unplug the serial adapter (with the pickup, all the USB cables; with the rfsnitch
  PCB, NewAE's CW501 probe or its CW502 amplifier, in the order that its section gives). Put the
  trigger probe on again from end to end: its plug in EXT, turned until it locks, its switch at 1X,
  its ground clip on GND and its hook on the metal of T.TRIG. Push in or tighten every other plug,
  clip and cable of the bench too. Then plug back in what you unplugged (with the PCB, the CW501 or
  the CW502, in the order that its section gives) and run spa.py again. One time, nothing else
  solved it on our bench, and we do not know why.

  The trigger probe's edge sets time 0 of each capture, so a loose contact there moves the whole
  capture. spa.py slides a capture at most 8 samples, 16 ns, each way to line it up ("Lining up the
  captures"). When one matches best at the end of that search, spa.py prints a line that ends in
  `again` and takes it again, up to twice. It stops if the third try fails too. In two of our tries
  with a loose trigger probe, 39 and 61 of 64 captures came more than 8 samples from the middle one.

  The `alignment:` line at the end of a run can show a loose contact. In the good runs printed on
  this page its standard deviation is about 0.6 ns with spa.py, and 2.2 ns to 2.6 ns with cpa.py. A
  spa.py run with the trigger probe loose printed 8.40 ns as it stopped.

  A loose contact can also slow a run with no message: a capture that comes a whole tick early or
  late, 125 ns at 8 MHz, can match the wrong tick. spa.py then averages it in, and needs more
  captures.
- The range in the first `auto offset` line changes from one run to the next: the probe's hook may
  not hold the metal of T.VCC. When ours did not, the range came out narrower, except once, when it
  came out wider, with more noise. A narrow range alone proves nothing, so compare it with that of a
  good run on your own board, and check the hook as "The probes" says. Ours read:

  | The hook | Our first board | Our second board, with no LED blinking |
  |---|---|---|
  | On the metal | -0.072 to +0.044 V, and one morning -0.052 to +0.032 V | -0.096 to +0.056 V |
  | Off the metal, or a bad contact | -0.048 to +0.040 V | -0.056 to +0.028 V, after we soldered next to T.VCC |

### More captures through the 10X probe

- spa.py or cpa.py needs many more captures through the 10X probe than in an earlier run: first
  check the probe's switch and its hook, as "If spa.py does not find the password" says. If they are
  right, the probe's long ground clip may be picking up more FM radio: how much it picks up depends
  on how its lead lies. Keep `--low-pass` in the lessons' commands, and lay the lead close to the
  probe's hook, or use the ground spring, a short spring that takes the place of the long clip. On
  our second board, with the LED off and the long clip as it first lay, spa.py took 2,271 to 4,579
  captures without the option and 540 to 581 with it. With the lead close to the hook it took 271 to
  423 either way ("Less noise: a ground spring or a coax cable" has the table). Bursts of noise from
  a source that we have not found can slow a run too ("The setups side by side").
- Through the 10X probe, spa.py needs more captures with a 10 Ω shunt than with the kit's 51 Ω. At
  3.3 V, with the probe and no amplifier, keep the 51 Ω ("The shunt's size"). At 5 V on the
  Notduino, use 4.7 Ω ("What changes" says why), a shunt we have not tried. On our fourth board,
  with the same chip and probe point, we ran the lesson's `spa.py --probe --low-pass` ten times for
  each cell of this table; 271 captures is the fewest it takes:

  | Captures of spa.py | LED off | LED blinking at 100 kHz |
  |---|---|---|
  | 10 Ω, in the morning | 271 to 1,201, median 714 | 846 to 1,386, median 1,121 |
  | 51 Ω, that afternoon | 271 to 579, six of the ten at 271 | 271 to 579, five of the ten at 271 |

### USB, supplies and the other devices

- A run stops halfway with an error after something on the bench moved or lost power: check that
  every USB device is back on the PC and T.VCC reads 3.0 V or more (3.8 V or more at 16 MHz), then
  start the run again. Keep your hands off the bench while a run goes on, and tape the cables down
  ("Good habits"). During one run of cpa.py, the USB hub with the serial adapter and the Bus Pirate
  6 on it lost its connection to the PC while one of us was moving the table; we did not prove that
  the move caused it. cpa.py printed `LinkError: read: USBError: [Errno 32] Pipe error`, opened the
  oscilloscope again, then stopped at the next write to the serial port, asking
  `is the serial adapter still plugged in?`. Switching the oscilloscope off and on during a run
  stopped spa.py with `the scope stopped answering`, and unhooking the probes during a run stopped
  it with `a capture is flat in samples 2000 to 3000, where the captures line up`.
- A program cannot open the serial port after you changed the setup: the serial adapter may not be
  back on the PC. Look for its port in Device Manager, as "Load the firmware" says. If the port is
  not there, push the adapter's USB plug in again. On our second board, after we unplugged the
  adapter to put a coax cable on, Windows no longer listed its port. Opening the port failed with
  `The system cannot find the file specified.` until we pushed the plug in again.
- At 5 V, JP4 pin 2, T.VCC and the shunt read lower than before: if the serial adapter is in a USB
  hub with a supply of its own, check that supply. At 16 MHz on our fourth board, our hub once ran
  without it, and the multimeter read:

  | | With the hub's supply | Without it |
  |---|---|---|
  | JP4 pin 2, where the supply comes in | 5.2 V | 5.02 V |
  | T.VCC | 4.68 V | 4.52 V |
  | Across the 10 Ω shunt | 82 mV | 75.1 mV |

  The chip drew 8 % less current. Both attacks still worked in all four runs of each, with that
  supply and without it. Take the readings of "Check the supply and the clock" before each run at
  5 V.
- The Bus Pirate 6 gives no answer, or its port does not open: wait and try again. Ours once gave no
  answer to a command while Windows still listed it, and answered the same command a minute later.
  Another time its port failed to open with `A device attached to the system is not functioning.`,
  and opened 2 s later. We have not found why.
- avrdude stops with `Error: unable to write flash (rc = -1)` while the LED blinks: stop the LED
  with `g` on the Bus Pirate 6 ("Set the LED blinking") and type the same command again. On our
  fourth board avrdude failed four times this way, two on each of two days, and the same command
  worked after the LED was off. On our other three boards, all 14 loads with the LED blinking
  worked. We have not found why.

### Cables, the terminator and the amplifier

The first two items are about a coax cable from X1, one of the board's SMA connectors, to channel 1,
in place of the 10X probe ("Less noise: a ground spring or a coax cable").

- Through that cable, spa.py climbs to a large M and prints `at the end of the search` many times,
  and an `auto offset` line warns that the traces span only a few codes: the jumper on JP2's pins 2
  and 4 may be missing. Unplug the serial adapter, put the jumper on, never across the row next to
  R1 ("Build the board" has a drawing), and plug the adapter back in. On our second board, four runs
  with the jumper took 271 captures each. Without it, spa.py warned `the traces span only 3 codes`,
  climbed to M = 16 and had found six of the seven characters when we stopped it after 10 minutes.
- Through that cable, channel 1 shows almost nothing, though the chip answers and the trigger works:
  if the jumper is on, test the cable. Unplug the serial adapter, take the cable off at both ends,
  and set the multimeter to its ohms range. The center pin at one end must read under 1 Ω to the
  center pin at the other end, and so must the two shells, the metal around the pins. A center pin
  must not read close to 0 Ω to a shell. Bend the cable a little next to each connector while you
  read, since a break can come and go. If a reading is wrong, take another cable. Put the cable on
  at both ends, then plug the adapter back in. Ours had broken at a connector: at 16 MHz, 64
  captures spanned a median of 2 mV from lowest to highest through it, and 238 mV through another
  cable of the same kind.
- Through the pickup and its amplifier, channel 1 shows almost nothing: check both ends of the
  amplifier's USB-C cable. If the end in the amplifier is loose, unplug all the USB cables before
  you push it in. Plug the other end into its USB hub last, after the amplifier's input and output
  are screwed on ("Wire it"). On our fourth board at 8 MHz we forgot to plug that cable in for two
  tries in a row. In the second, 64 captures spanned a median of 4 mV. With the amplifier powered
  they spanned 708 mV. A 10 dB attenuator, which makes the signal smaller, was before the amplifier
  every time.
- Check what is on channel 1's input each time you change the setup:

  | What goes into channel 1 | The 50 Ω terminator |
  |---|---|
  | The 10X probe ("The probes") | Off |
  | The coax cable from X1 ("Less noise: a ground spring or a coax cable") | Off. With it on, and the jumper on JP2, T.VCC would fall to about 1 V and the chip would reset |
  | The CW501, NewAE's differential probe ("The CW501 and its supply") | Off. With it on, the trace would be half as tall |
  | The pickup, with its amplifier or without it ("The amplifier and the 50 Ω load", "The pickup with no amplifier") | On |
  | The rfsnitch PCB with no amplifier ("The rfsnitch PCB") | Off, as in our first runs with it |
  | The CW502, NewAE's amplifier, after the pickup or on X1 ("NewAE's CW502 amplifier") | On |

  With the pickup, unplug all the USB cables before the terminator goes on or off ("Wire it"). If
  the CW502 is its amplifier, also unplug the CW503, which powers the CW502. With the CW502 on X1,
  unplug only the CW503. If you change the terminator with the CW501 on the board, set the CW501's
  null again ("Set the CW501's null").

### Parts in receptacles

This part is only for boards where the shunt or other parts plug into receptacles, small sockets
soldered in the board's holes. On a kit built as "Build the board" says, only the chip plugs in,
into its socket: skip this part.

<details>
<summary>What went wrong with our plug-in parts</summary>

- T.VCC reads low, yet the chip answers: R1's place may be empty. If it is, unplug the serial
  adapter at once, put the shunt in and plug the adapter back in: the chip must not run that way
  ("Plug-in shunts"). It can still answer, and spa.py can even find the password: AVCC, the chip's
  other supply pin, and the RX pin still get a voltage, and we think the chip runs from them. On our
  third board, which had receptacles at R1 then, the probe read T.VCC at 2.34 V with nothing in
  them, less than the 2.4 V the chip needs at 8 MHz [9], and at 3.05 V with the shunt back in. The
  reset at low voltage ("The shunt's size") should have stopped it there: we did not read that
  chip's fuses that day. On our fourth board, with R1's place empty, avrdude stopped twice in a row
  with `Error: programmer is out of sync` and `Error: unable to write flash (rc = -1)`, and loaded
  the firmware after the shunt was back in. Look at R1's place before you plug the serial adapter
  in.
- T.VCC reads under 3.0 V, or changes from one check to the next: a part may not be all the way in
  its receptacles. Unplug the serial adapter, push each plug-in part in as far as it goes, plug the
  adapter back in and read T.VCC again. On our fourth board the probe read T.VCC at 2.45 V to 2.98 V
  in six checks. Between them we pushed the shunt in, tried a second one and worked on R5's contact.
  After one more try it read 3.127 V. Check a plug-in shunt with the multimeter as "Plug-in shunts"
  says, never with a probe across it ("A ground clip goes only on GND").
- The readings do not fit the board you think you have: a part from an earlier test may still be in
  its receptacles, or in the wrong ones. On our fourth board a 220 µF capacitor stayed at C6 for
  five SPA runs after its test, and another time we plugged it into C7, before R5, in place of C6.
  On that board, with a 10 Ω shunt and the LED blinking, the noise at T.VCC from 0.5 MHz to 20 MHz,
  after the high-pass filter, was 2.0 mV rms without the capacitor at C6 and 0.9 mV with it. Write
  down what is in each receptacle, and look again before each run.

</details>

## Experiments with the probe

The lessons worked, but the probe's captures were noisy. This part asks where the noise comes from
and how to get less of it. You can skip it the first time. When your runs take too many captures, go
to "Which cure for which noise": one table says what helps with each noise.

Our boards go by number ("Our boards, by number"). The probe's attacks in this part ran on the first
two, which have the kit's 51 Ω at R1.

If you come from the pickup, go back to the bench of the lessons first. Unplug all the USB cables,
first the amplifier's, then the serial adapter, and take the amplifier, the coax cable and the 50 Ω
terminator off. Take R1 out with the pickup that is soldered to it ("Take a part out"). If you used
our PCB, take its three wires off JP2, and see that the adapter's VCC wire is back on JP4 pin 2.
Then solder a 51 Ω resistor at R1, the kit's spare one: with the pickup's 10 Ω there, spa.py needs
more captures through the probe ("More captures through the 10X probe"). Put both probes on as "The
probes" says, and plug the serial adapter and the oscilloscope back into the PC.

| Section | What it asks | What it needs besides the lessons' bench | What came out |
|---|---|---|---|
| "What the probe sees" | How much of a capture is noise, and what is that noise? | Nothing | The signal was about 22 times the noise, and most of that noise is FM radio and the oscilloscope's own |
| "Along the supply" | Where does the chip's current show? | A loop soldered at T.+3.3V | After the shunt: 75 mV there, and 7 mV or less before it |
| "A second board, with only C1 on its supply" | Which board did the next two sections use? | A second Notduino, without C2 to C7 | Both attacks worked. The night of those runs, it picked up more radio than the first board had |
| "Noise on purpose: the LED" | Does noise on the supply slow the attacks? | That board, a red LED and a Bus Pirate 6 [33], a USB tool whose pins you set by typing commands | On this board it seems so, a little: with `--low-pass`, 766 captures with the LED blinking and 581 with it off, one run each. On our fourth board the LED slowed some ways of measuring much more ("The setups side by side") |
| "Less noise: a ground spring or a coax cable" | How does the radio get in, and how do we keep it out? | The probe's ground spring, or a coax cable and a jumper | Through the loop of the ground lead, we think. On the second board, with the spring or the cable, every spa.py run took 271 captures, the fewest it can |
| "The parasite radio" | Can we hear that radio? | Nothing | Yes |

The sizes of the noise in mV are our own measurements: the programs here do not print them. On your
bench, the number of captures that spa.py takes gives you an idea of how noisy it is, but luck moves
it too. We ran most attacks both without `--low-pass` and with it, to see what the option changes.
Most runs use the password firmware: load it back as "Load the firmware" says.

### How to read our numbers

The tables from here on use these numbers:

| Number | What it says | Better when |
|---|---|---|
| Captures, in spa.py | How many recordings the whole password took | Smaller. 271 is the fewest for our password |
| M | How many captures spa.py averaged for each attempt | Smaller. 1 is the least |
| Sigma | How far the leading character's score was above the average of the other 35, in standard deviations | Larger. spa.py asks for more than 5, twice: a wrong character can lead once by luck |
| Captures or traces, in cpa.py | How many recordings the whole key took | Smaller |
| Median over 20 orders | We ran the attack 20 times on the same captures, each time in another order, and took the count in the middle | Smaller |
| Size of r | How closely the voltage follows a guess, from 0 to 1 | The right guess is far above the best wrong one |
| mV rms | A kind of average size of the noise | Small next to the signal |
| Signal over noise | The signal's height divided by the noise's rms: 75 mV over 3.4 mV is 22 | Larger |

Each sum is worked out in the lessons: rms and M in "Noise, and why we average", sigma in "A score
for each candidate", and r in "Guess, predict, compare". The units and the median are in "Words you
will meet".

### What the probe sees

How much of a capture is the chip, and how much is noise? To find out, we had the chip check the
wrong password "0" 64 times in each of three setups. Each panel shows one of the captures in orange
and the average of the 64 in blue, as they came from the oscilloscope, not lined up or filtered:

![The check of "0" through the probe and through the amplifier](docs/img/plain_1_probe_and_lna.png)

- Top: the probe of the lessons, its tip on T.VCC of our first board.
- Middle: the same probe with its tip on GND, next to its own ground clip. There is nothing to
  measure there, so all that it shows is noise.
- Bottom: our fourth board through our pickup and its amplifier. Its scale is in hundreds of
  millivolts, and the other two are in tens.

The first two are from the evening of the runs that the lessons show, and the last is from the runs
of "The SPA through the pickup". We measured two things from 2.6 µs to 8 µs after the trigger, away
from the trigger pin's dips. For both, the captures went through the high-pass filter and were lined
up with their average:

- The size. In the average of 64 captures, T.VCC moves about 75 mV from its lowest to its highest
  point. That is 7.5 mV at the oscilloscope's input, because a 10X probe divides by 10. Through the
  transformer and the amplifier, the oscilloscope sees about 1,400 mV.
- The noise. A typical capture, the median one, is 3.4 mV rms away from the average through the
  probe, and 18.8 mV away through the amplifier. So the probe's signal was about 22 times its noise,
  and the amplifier's about 74 times. That is the signal over noise of the table above, and later
  parts compare setups by it. For scale: in the tables of "The setups side by side", every setup at
  48 or more found the password with the fewest captures, 271, in every run. Those at 31 or less
  needed more in most runs.

The two deepest dips of the top panel are at the edges of the trigger pulse, at 0 µs and 2.25 µs.
They come with the trigger pin's switching, not with the check, and show before the shunt too
("Along the supply"). With the tip on GND the average moves by less than 4 mV there, about as little
as elsewhere, so the probe's lead does not pick them up by itself.

Where does the noise come from? With its tip on GND, the probe still shows 3.6 mV rms in a typical
capture. On T.VCC it shows 3.9 mV, nearly the same, so most of the noise does not come from the
chip. (Both are after the high-pass filter and before the captures are lined up. Lined up, the
3.9 mV comes down to the 3.4 mV above.) To see what the noise is, we took the captures apart by
frequency ("A trace is many waves at once"):

| Part of the noise, in a typical capture, not filtered and not lined up | Tip on T.VCC | Tip on GND |
|---|---|---|
| The slow part, 0.5 MHz to 20 MHz | 1.55 mV rms | 0.80 mV rms |
| The fast part, above 20 MHz | 3.54 mV rms | 3.47 mV rms |
| In the fast part: radio, 80 MHz to 110 MHz | 2.83 mV rms | 2.83 mV rms |
| In the fast part: the oscilloscope's own noise | about 2 mV rms | about 2 mV rms |

Sizes in rms add up through their squares (the folded part of "Noise, and why we average"). The slow
and the fast part on T.VCC make √(1.55² + 3.54²) = 3.9 mV, and the radio and the oscilloscope's
noise make √(2.83² + 2²) = 3.5 mV, the fast part. So the biggest part counts most, and here it is
the radio.

The oscilloscope's own noise counts ten times because of the 10X probe. Of the chip's 75 mV, 7.5 mV
reach the oscilloscope. There, at spa.py's 0.1 V a division, the oscilloscope adds about 0.2 mV of
its own noise. Then it multiplies everything by 10, to show the voltage at the tip: the signal is
75 mV again, and that noise is now 2 mV. It is spread about evenly up to 250 MHz, far above the
20 MHz limit. 250 MHz is half of the 500 MSa/s, and the highest frequency that these captures can
show as it is: a wave needs more than two samples each time it repeats. "The parasite radio" shows
what becomes of a faster one.

The radio is around the FM radio band, 87.5 MHz to 108 MHz in most countries. The oscilloscope's
20 MHz limit weakens it without taking it out, and `--low-pass` takes almost all of it out of the
traces that spa.py and cpa.py use ("The filter"). One music station is at 87.8 MHz, and our program
parasite_radio.py played it from this probe ("The parasite radio"). "Less noise: a ground spring or
a coax cable" looks for where the radio gets in on our second board.

### Along the supply

The lessons put the probe after the shunt. To see why, we moved its tip along the supply of our
first board, on the evening of "What the probe sees", while the chip checked "0" again. We took 64
captures at each of three points:

![The three points along the supply, drawn](docs/img/setup_along_supply.png)

The figure has one panel for each point, in the same order:

![The check of "0" at three points of the supply](docs/img/plain_3_along_the_supply.png)

This is how far the average of the 64 moves, from its lowest to its highest point, after the
high-pass filter:

| The probe's tip on | From 2.6 µs to 8 µs | At the edges of the trigger pulse |
|---|---|---|
| GND, to compare (the middle panel of "What the probe sees") | 3 mV | less than 4 mV |
| 1: T.+3.3V, where the supply comes in | 5 mV | about 20 mV |
| 2: R1's supply end, after R5 and C6 | 7 mV | about 23 mV |
| 3: T.VCC, after the shunt | 75 mV | about 86 mV, the chip's own work included |

The chip's work shows clearly only after the shunt. The capacitors keep R1's supply end almost
constant, and each jump of the chip's current moves the other end ("The board"). The 7 mV is radio
left in the average, and short, fast wiggles from 5.6 µs to 7.2 µs, when we think the chip starts to
send its answer.

The edges of the trigger pulse show before the shunt too. They come from the trigger pin, whose
current does not go through the shunt ("The board"). The supply came in quiet already, so these
captures cannot show what the filter of R5 and C6 takes out.

If you try it, first solder a loop at T.+3.3V as "Build the board" says, with the serial adapter
unplugged and both probes off the board. While you measure, leave the ground clip on the GND test
point next to the RST button, and unplug the adapter each time before you move the tip ("Good
habits").

### A second board, with only C1 on its supply

![The second Notduino: C2 to C7 are left out and C1 stays](docs/img/plain_nobulk.jpg)

Our second Notduino is like the first, with 51 Ω at R1 and R5 and the 8 MHz crystal, but C2 to C7
are left out. The dashed white line in the photo goes round their places, and the black tape is only
our label. On the first board those capacitors keep the supply almost constant. Here the supply has
only C1, 100 nF, after R5, so noise on it moves T.VCC much more, and the next section uses that.
This board is an experiment: build yours as NewAE ships the kit ("You need").

One night, with the LED of the next section off, we ran both attacks on it through the probe with
its long ground clip. Without `--low-pass`, spa.py took 4,579 captures and cpa.py 1,500 traces. With
it they took 581 and 400. Without the option both needed more than on the first board, and we think
the reason was radio. The chip's signal was about the same: 82 mV from 2.6 µs to 8 µs, and 75 mV on
the first board. But the radio in a typical capture, from 80 MHz to 110 MHz, was 11.0 mV rms, and
2.83 mV on the first board. How much radio the wires pick up depends on how they lie and what is
near them, and it changes from hour to hour. On another night the same board had 1.6 mV to 3.9 mV.
So these runs do not show what the missing capacitors change.

Two parts plug in and come out: the LED of the next section, with its long leg in one of C3's holes,
and later a 220 µF capacitor, in C6's. We soldered pin receptacles in those holes, small sockets
that take one leg each. (In the photo, C6 has none yet.) They are Mill-Max 0132-0-15-15-30-27-04-0,
whose tail is 0.020 in (0.51 mm) across and fits the board's small holes. They take legs from 0.015
in to 0.025 in (0.38 mm to 0.64 mm) across [34].

### Noise on purpose: the LED

To show what noise does, we add some on purpose: a red LED that blinks 100,000 times a second on the
board's supply. At that speed it looks lit all the time. You do not need to make noise like ours. On
a board with all the kit's capacitors, like yours, the LED changes the captures very little, so you
can read this section and leave your board as it is.

A Bus Pirate 6 [33] switches the LED on and off through its pin IO7. The two probes go as in "The
probes". With the serial adapter and the Bus Pirate 6 unplugged from the PC ("Good habits"), make
three connections, as in the drawing below:

| From | To |
|---|---|
| The LED's long leg, the anode | R1's supply end. On our second board, a receptacle in C3's hole nearer R1. On a kit, where C3 is in its holes, JP2's pin 1 |
| The LED's short leg | IO7 of the Bus Pirate 6 |
| GND of the Bus Pirate 6 | JP2's pin 5 or 6 |

The Bus Pirate 6 has a 120 Ω series resistor on each IO pin [33], which limits the LED's current.
With another tool, put about 120 Ω in series with the LED.

![The LED and the Bus Pirate 6 on the second board, drawn](docs/img/setup_led.png)

The board has no numbers printed at JP2. Turn it so that R1 is above JP2, as in this photo, and its
pins are these:

![JP2's six pins with their numbers, and a red cross between pins 1 and 2](docs/img/plain_jp2.jpg)

JP2 on our first board, with no jumper on it; the second board's is the same. Pins 1 and 2 are R1's
two ends: pin 1 the supply end, and pin 2 the chip's end, the same point as T.VCC. Never put a
jumper across them while you measure: that is the red cross. Pins 3 and 4 each go to both SMA
connectors, X1 and X2, and pins 5 and 6 are GND.

With the three connections made, plug the serial adapter back in. The Bus Pirate 6 comes later, in
"Set the LED blinking".

The LED is between the supply and IO7. When IO7 is low, at 0 V, current flows from the supply
through the LED into IO7 and back to the board through the GND wire, and the LED lights. When IO7 is
high, both legs of the LED are at about the same voltage, no current flows, and the LED is dark.

The LED's current goes through R5 too and pulls T.VCC down, by 0.18 V on average on our first two
boards: from 3.07 V to 2.89 V on the first, and from 3.08 V to 2.90 V on the second, with dips to
about 2.8 V. On our fourth board, with a 10 Ω shunt at R1 and the LED blinking, T.VCC read 2.94 V to
2.95 V on average, and both attacks still worked through the pickup.

With the LED blinking, all three boards were under the 3.0 V that "The probes" asks for. The chip
can reset itself when its supply falls below a level between 2.5 V and 2.9 V, which depends on the
chip ("The shunt's size"). Ours kept running. If yours resets, spa.py and cpa.py print
`the target restarted`, or `no b'password'` or `no b'aes'` if the chip cannot start at all. In both
cases, unplug the serial adapter and the Bus Pirate 6, then put a wire in R5's place as "The probes"
says. We have not tried the LED that way.

On our first board C6 keeps the supply almost constant ("The board"). On the day of "What the probe
sees", with the LED blinking, the lessons' commands found the password with 811 and 963 captures and
the key with 300 traces. Without the LED, that day, they took 425 to 963 captures and 300 traces. So
on a kit, do not expect the slow swings of T.VCC that the second board shows below. On the second
board we kept R5 at 51 Ω for this experiment, because the swings come from it.

#### Set the LED blinking

<details>
<summary>The steps, with a Bus Pirate 6</summary>

1. Plug the Bus Pirate 6 into the PC. It shows up as two serial ports: find their names as "Load the
   firmware" says for the serial adapter.
2. Open a terminal in the `rfsnitch` folder. On Windows 11 use Windows Terminal (type Terminal in
   the Start menu): in our tests the older console window, conhost, showed codes such as `[0K` as
   text.
3. Open one of the two ports, with its name in place of COM7. Leave out the `--dtr 0` of "Check the
   chip": our runs opened this port with DTR on.

   ```
   venv\Scripts\python -m serial.tools.miniterm --eol CR --raw COM7
   ```

   With `--eol CR`, Enter sends a CR (carriage return) alone, the one character that ended each
   command in our runs. With `--raw`, miniterm shows what the Bus Pirate sends unchanged.
4. Press Enter. If the Bus Pirate asks about VT100 color mode, answer `n` and press Enter. It is
   ready when it shows `HiZ>`. If nothing answers, press Ctrl+] to close miniterm, and open the
   other port.
5. Type the text after each `>` below and press Enter: `m dio`, `W 3.3`, `G 7`, then `100kHz` and
   `50%` when it asks. The other lines are its answers.

We used the Bus Pirate firmware from its main branch at commit 7c564eb:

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

`m dio` picks the mode where you set the pins yourself. `W 3.3` turns on the Bus Pirate's power
supply at 3.3 V on its VOUT pin. Its IO pins need a voltage there to work [33]. Leave VOUT
unconnected. `G 7` makes IO7 switch at 100 kHz, high half of the time and low the other half. The
LED goes on blinking after the port is closed, so you can leave miniterm with Ctrl+] and open the
port again later with the same command: Enter then shows `DIO>`. `g` stops the LED and leaves it
off. Stop it before you load firmware: on our fourth board avrdude failed with the LED blinking
("USB, supplies and the other devices"). When you finish with the LED, type `g`, unplug the serial
adapter and the Bus Pirate 6 from the PC, and take the three connections off the board: "Less noise:
a ground spring or a coax cable" measures with the LED off.

</details>

#### What the LED does

![The LED in a receptacle at C3](docs/img/plain_nobulk_led.jpg)

The LED that we added is the large red one in front, its long leg in the receptacle at C3. The white
wire goes from its short leg to IO7, and the black one joins GND of the Bus Pirate 6 to JP2.

![The second board with the LED and the Bus Pirate 6](docs/img/plain_nobulk_bench.jpg)

The red LED lit in this photo is the board's power LED. The one we added is dark here.

With the LED blinking, run cpa.py or spa.py as in the lessons. On our second board the oscilloscope
then shows mountains: T.VCC climbs and falls every 10 µs, with the chip's fast wiggles on top. Here
they are at cpa.py's 5 µs a division, where seven of them fit on the screen (spa.py's 2 µs a
division shows fewer and wider ones):

![The LED blinking: mountains](docs/img/plain_screen_led_on.jpg)

With the LED off, the same screen shows no mountains, only the chip's fast wiggles on a flat line.
The two groups of spikes, 43 µs apart, are noise. We do not know where it comes from:

![The LED off: no mountains](docs/img/plain_screen_led_off.jpg)

The LED and the chip take their current from the same point of the supply, between R5 and R1. On our
second board only C1, 100 nF, is there. When IO7 goes low, the LED lights and takes its current from
C1, faster than R5 can fill C1 again, so the voltage falls. When IO7 goes high, the LED goes dark,
R5 fills C1 again, and the voltage rises. T.VCC, on the other side of R1, moves with it, 100,000
times a second.

How long a capacitor takes to fill through a resistor depends on both. Ohms times microfarads gives
a time in microseconds. C1's 100 nF is 0.1 µF, and 51 Ω × 0.1 µF = 5.1 µs. In that time the voltage
goes about two thirds of the way to its final value, fast at first and then slower. The LED switches
every 5 µs, so the voltage never gets there: it climbs, falls and climbs again. With 220 µF at the
same point, 51 Ω × 220 µF = 11,220 µs, about 11 ms. That is 2,200 times longer, so in 5 µs the
voltage hardly moves.

![The LED's mountains at T.VCC, and a bulk capacitor](docs/img/plain_4_led_mountains.png)

The blue line in the figure is the capture smoothed, to leave the chip's fast wiggles out: each
point is the average of the 250 ns around it, two ticks of the chip's clock. Smoothed, a capture
spans about 40 mV from its lowest point to its highest with the LED off, and about 200 mV with it
blinking. Then, with the serial adapter unplugged, we put a 220 µF electrolytic into the receptacles
at C6, its negative leg in the hole marked with a minus sign. With the LED blinking, a smoothed
capture now spans about 34 mV, and the mountains are gone: the LED's current comes out of the big
capacitor.

To see if the mountains slow the attacks, we ran both attacks with nothing at C6 and with the 220 µF
there. These are the captures that spa.py took and the traces that cpa.py took, one run each:

| Second board | Nothing at C6, LED off | Nothing at C6, LED at 100 kHz | 220 µF at C6, LED off | 220 µF at C6, LED at 100 kHz |
|---|---|---|---|---|
| spa.py without `--low-pass` | 4,579 | 4,595 | stopped by us at 20 minutes, two characters found | the same |
| spa.py with it | 581 | 766 | 579 | 883 |
| cpa.py without it | 1,500 | 1,900 | 2,600 | 3,400, in 661 s |
| cpa.py with it | 400 | 600 | 300 | 600 |

In the runs that finished, the attacks took up to twice as many captures with the LED blinking, and
the capacitor did not make that better. Two noises are at work here, and each has its own filter
("The filter"):

- The mountains are slow, 100,000 a second. The high-pass filter of spa.py and cpa.py takes most of
  them out even without the capacitor, so we think the capacitor had little left to do. A little of
  the LED's noise gets through. We took 64 captures before each spa.py run with nothing at C6. After
  the high-pass filter, before they were lined up, a typical one had 1.5 mV rms of noise from
  0.5 MHz to 20 MHz with the LED off, and 2.2 mV or 2.3 mV with it blinking.
- The radio is fast, and only `--low-pass` takes it out. In every column, the runs with the option
  needed far fewer captures.

With `--low-pass`, the runs with the capacitor came out much like those without it. Without the
option they came out worse with the capacitor. That does not prove that it is to blame, because the
radio was at least as strong then: 11.7 mV and 17.2 mV rms in the FM band just before those spa.py
runs, and 9.9 mV to 11.4 mV before the ones with nothing at C6. The capacitor does not bring the
radio in: on another morning we plugged it in and took it out again with no wire moved, and the FM
band stayed at 16.4 mV to 17.7 mV.

![Pin receptacles at C6, with the capacitor in them](docs/img/plain_receptacles.jpg)

The 220 µF capacitor in the receptacles at C6; C8, C9 and the crystal sit in receptacles too. The
200 on C9 is the code for 20 pF, inside the data sheet's 12 pF to 22 pF [9].

### Less noise: a ground spring or a coax cable

On our second board, as on the first, the biggest part of the noise through the probe was FM radio
("What the probe sees"). We think it gets in through a loop. The tip on T.VCC, the long ground lead
and the board between them make a loop, the colored area in the drawing below, and a radio wave
through a loop of wire makes a voltage around it, as in an antenna. So we made the loop smaller, in
three ways. The first one costs nothing.

![The long ground clip's loop and the ground spring's, drawn](docs/img/setup_spring.png)

Each way has two numbers below, from one night on our second board, with the LED off and no
capacitor at C6. The first is a typical capture's noise around the FM band, from 80 MHz to 110 MHz,
in mV rms. The second is how many captures each run of spa.py took without `--low-pass`; 271 is the
fewest it can take. With the lead as it first lay, they were 6.8 mV to 11.3 mV, and 2,271 to 4,579
captures.

1. Keep the long ground lead close to the probe's hook: 2.0 mV, and 271 and 384 captures.
2. Put the probe's ground spring in place of the long lead: 1.0 mV, and 271 captures twice.
3. Use a coax cable in place of the probe: 1.0 mV, and 271 captures twice.

The radio also changes by itself. That night, with the probe and its clip not moved, the FM band was
about 11 mV in the first hour and 6.8 mV an hour and a half later. So to compare two setups, run
them one right after the other. Here more than an hour passed between the last run with the lead as
it first lay and the runs of the three ways, so part of the drop may be the radio's own. The radio
gets in even with no power on the board: another morning, the FM band was 8.1 mV with the board on
and 4.3 mV with the serial adapter unplugged.

Even with the tip on GND right next to its clip, the long lead still makes a loop with the probe. On
our first board that loop alone picked up as much radio as with the tip on T.VCC, and on the second
almost none. We do not know why.

A ground spring makes the loop tiny. It is the oscilloscope's ground, as the clip was, so its free
end goes on GND only: on JP2's pin 5 or 6, from the back of the board. **Never touch JP2's pins 1
and 2 with it:** they are R1's two ends, and the spring would join them to GND, a short circuit
("The oscilloscope's ground").

1. Unplug the serial adapter from the PC and take the 10X probe off the board. JP2 must have no
   jumper.
2. Take the cover with the hook off the probe. Under it is the bare tip, a thin metal point, and
   behind the tip a metal ring, the probe's ground. Take the long ground lead off too, and put the
   spring on the ring.
3. Turn the board over onto something that does not conduct. Check that the trigger probe's hook and
   clip are still in place.
4. Find JP2's pin 5 or 6 with the photo below. With the board still off and the multimeter on its
   ohms range, check that there is less than 1 Ω between that pin and the GND test point next to the
   RST button, and that it is still so after a few seconds.
5. Fasten the probe so that it cannot move, its tip on T.VCC's solder joint and the free end of the
   spring on that pin. A stand and a clip held ours, with no hand on it, through four spa.py runs
   and two cpa.py runs, about 6 minutes. When we held it by hand, two of our three tries lost the
   contact.
6. Plug the serial adapter back in and run spa.py as in "Run the SPA yourself". If the probe slips,
   lift it off, press Ctrl+C and unplug the serial adapter before you put it back.

![JP2's six joints on the back of the board, the tip on T.VCC and the end of the spring at pin 6](docs/img/plain_spring.jpg)

This is the back of the board, so left and right are swapped. The numbers are JP2's pins. The spring
is the thin bright wire: one end goes round the probe, and the other is at pin 6, which is GND. Pin
5 is GND too. The red crosses are on pins 1 and 2, which the spring must never touch. To find the
six joints on your board, look for the words Default Jumper. They are printed twice: take the ones
nearer T.VCC's joint, where the white box goes around pins 2 and 4. The small photo in the corner
shows the whole scene. We held the probe by hand there, with its long ground lead still on: take
yours off.

A coax cable leaves almost no loop at the board, because its shield joins the board's GND right at
the connector. NewAE's guide connects the oscilloscope this way [1].

![The jumper on JP2 and the coax cable from X1, drawn](docs/img/setup_coax.png)

1. Unplug the serial adapter from the PC. Take the 10X probe off the board and off channel 1. The
   trigger probe stays on T.TRIG. If the board is still upside down, turn it back, and check the
   trigger probe's hook and clip.
2. Put a jumper on JP2's pins 2 and 4, as in the drawing: it joins T.VCC to the SMA connectors.
   Never put it across pins 1 and 2, the row next to R1: that joins the two ends of R1, and there is
   nothing left to measure.
3. Run a coax cable from either SMA connector to channel 1. Channel 1 must have no 50 Ω terminator:
   one would pull T.VCC down to about 1 V, where the chip resets.
4. Plug the serial adapter back in, and run spa.py and cpa.py with `--coax` in place of `--probe`.
   The cable does not divide the signal, so the option sets 1X and 0.02 V a division, with AC
   coupling.

Load the password firmware for spa.py, and the AES firmware for cpa.py ("Load the firmware", "Load
the AES firmware"). Through the cable, add `--low-pass` only to spa.py ("The setups side by side"
says why):

```
venv\Scripts\python spa.py --port COM5 --coax --low-pass
venv\Scripts\python cpa.py --port COM5 --coax --traces 10000 --every 100
```

If a program asks for `a larger volts per division`, add `--volts-per-div 0.05`, one step above the
0.02 of `--coax`. If it warns that the traces span only a few codes, check the jumper ("Cables, the
terminator and the amplifier").

A terminator would pull T.VCC down because the SMA connector has T.VCC's 3 V on it: R5, R1 and the
terminator's 50 Ω would be one after the other between 3.3 V and GND. Resistors in a row add up:
51 + 51 + 50 = 152 Ω. They would draw 3.3 V / 152 Ω = 22 mA, and that current through 50 Ω leaves
only about 1.1 V at T.VCC.

![The coax cable from the SMA connector to channel 1](docs/img/plain_coax.jpg)

The screen in this photo does not show an attack. It is at 1 V a division in DC, where T.VCC is a
flat line near 3 V. spa.py sets AC and 0.02 V a division, and then the screen looks like the one in
the drawing above.

This graph compares the noise of a capture with the long clip, with the spring and through the
cable:

![The noise of one capture, frequency by frequency](docs/img/plain_5_noise_by_frequency.png)

It is a spectrum, with frequency along the bottom: slow waves are on the left and fast ones on the
right ("A trace is many waves at once"). The higher the line, the more noise a capture has at that
frequency. Mind the scale at the side: each labeled mark, 0.01, 0.1, 1 and 10 mV, is ten times the
one below it, so a rise that looks small can be ten times more noise. Three things to look at:

- The shaded band is FM radio. With the long clip, peaks rise there. The strongest, the station at
  87.8 MHz, is 4.3 mV with the long clip, 0.74 mV through the cable and 0.26 mV with the spring,
  about 16 times less than with the clip.
- The low, flat part of each line, to the right of the FM band, is mostly the oscilloscope's own
  noise. The cable's line is lower, because the 10X probe divides the chip's signal by 10 before the
  oscilloscope adds that noise, and the cable does not ("What the probe sees").
- The thin spikes at 8 MHz, 16 MHz, 24 MHz and so on come from the chip's clock. Those at 62.5 MHz,
  125 MHz and 250 MHz are the oscilloscope's own.

Each line is the median of 64 captures, with their average taken out first.

Keep the probe at 10X: at 1X it weakens the chip's fast changes ("The probes"). The cable, also at
1X, keeps them. Keep the 20 MHz limit on, as spa.py and cpa.py set it. Another morning, at 10X, a
typical capture had 29.8 mV rms of noise with the limit off and 6.2 mV with it on (after the
high-pass filter, before the alignment). Almost all of the difference was FM radio.

The table sums up the night of the three ways, on the second board with the LED off and no capacitor
at C6. Both bands are rms, split as in "What the probe sees". Each spa.py and cpa.py number is one
run's captures or traces.

| Second board, the LED off | 0.5 MHz to 20 MHz | FM band | spa.py without `--low-pass` | spa.py with it | cpa.py without | cpa.py with |
|---|---|---|---|---|---|---|
| 10X probe, long ground clip | 1.5 mV | 6.8 mV to 11.3 mV | 4,579, 2,427 and 2,271 | 581, 581 and 540 | 1,500 | 400 |
| 10X probe, the long clip closer to its hook | 1.5 mV | 2.0 mV | 271 and 384 | 271 and 423 | 300 | 300 |
| 10X probe, ground spring | 1.5 mV | 1.0 mV | 271 and 271 | 271 and 271 | 300 | 300 |
| Coax cable, `--coax`, the jumper on JP2 | 1.2 mV | 1.0 mV | 271 and 271 | 271 and 271 | 200 | 400 |

Read the table down its FM band column: the less radio gets in, the fewer captures the attacks need
without `--low-pass`. With the spring or the cable there is little radio left for the option to take
out, and spa.py took 271 captures either way. Through the cable, cpa.py took 200 traces without the
option and 400 with it, but those are one run each, and luck alone can move a run that much ("How
many captures"). With little radio to take out, the option can even cost cpa.py some captures: "The
setups side by side" says when to add it.

Use the spring or the cable where the board allows them. With the long clip, keep its lead close to
the probe's hook, and keep `--low-pass` on. To go back to the probe with its long clip, unplug the
serial adapter first. Take off the spring and turn the board back, or take off the cable and its
jumper. Put the hook and the long lead back on the probe, and put it on the board as "The probes"
says.

### Which cure for which noise

These are the noises whose cause we know, and what helps with each:

| Noise | How to know it | What helps |
|---|---|---|
| The oscilloscope's own: about 2 mV rms at the tip of the 10X probe | It is about the same in every run, even with the probe off the board and its ground clip on its own tip | A coax cable in place of the 10X probe, or the average of more captures |
| FM radio: with the long ground clip, up to 6.2 mV rms on our first board and up to 17.7 mV on our second | It changes with how the ground lead lies, and from hour to hour | A small loop: the lead close to the hook, the ground spring or the coax cable. Then `--low-pass` |
| The supply moving: about 200 mV from lowest to highest with the LED on our second board | It is slow, and both ends of the shunt move together | The kit's capacitors, the high-pass filter, or the pickup, which measures across the shunt |
| Captures that start a little early or late: they spread over 2.4 ns | Steep edges blur in the average | The alignment ("Lining up the captures") |

Some captures through the 10X probe also have bursts of noise, and we do not know where those come
from ("The setups side by side").

### The parasite radio

This part is optional: no other part needs it.

The probe's long ground lead picks up FM radio, and the strongest peak in our captures, at 87.8 MHz,
is a music station ("What the probe sees"). You can hear it: parasite_radio.py turns the
oscilloscope's own samples into sound on the PC. We call it a parasite radio, because its antenna is
a wire that is there for another job.

It uses the bench of the lessons: the 10X probe on channel 1, its tip on T.VCC and its long ground
clip on GND. Let the lead hang this time, since the radio is what you want. If you tried the spring
or the cable, unplug the serial adapter first, take the cable and its jumper off, and put the probe
back with its hook and its long lead ("The probes"). The program talks only to the oscilloscope, so
the board may run any firmware. It may even be off, but then our probe picked up about half as much
FM radio ("Less noise: a ground spring or a coax cable").

An FM station sends a wave at its frequency, here 87.8 million times a second, and the music moves
that frequency up and down by up to 75 kHz [35]. The program turns the 20 MHz limit off, since it
would weaken the station, and has the oscilloscope take records of 2.8 s, 14 million samples each.
That makes a sample rate of 5 million samples a second.

That rate is far too low to follow a wave of 87.8 MHz, on purpose. Think of a wheel in a film that
seems to turn slowly backward: between two pictures it makes almost a whole turn, so each picture
shows it a little behind the last one. The samples do the same to every wave faster than half the
sample rate: they show a slower wave in its place. In the drawing, the red dots are the samples.
From the first dot to the second, the gray wave goes down and almost all the way up again: almost a
whole turn, so the second dot is only a little lower. Follow the dots:

![A fast gray wave, eleven red dots on it, and the slow red wave that the dots draw](docs/img/concept_aliasing.png)

This is called aliasing, and we say that the fast wave folds down. It lands at its distance from the
nearest multiple of the sample rate. In the drawing, the dots take 10 steps while the gray wave
makes 9 turns, so they show 10 - 9 = 1 turn. The multiple of 5 MHz nearest to 87.8 MHz is 90 MHz, so
the station lands at 90 - 87.8 = 2.2 MHz. The chip's clock folds down too, and shows as thin peaks
in the figure below: 8 MHz lands at 10 - 8 = 2 MHz, and 16 MHz, twice the clock, at 16 - 15 = 1 MHz.

The program keeps a band 240 kHz wide around 2.2 MHz and follows how the frequency there moves: that
movement is the sound. Then it takes out what is above 15 kHz, undoes the station's boost of the
high notes, as an FM radio does, and plays what is left.

![The parasite radio: the station folded down, and demodulated](docs/img/radio_1_spectrum.png)

The figure shows one record of 2.8 s from our third board, and each of its two plots is a spectrum.
In the upper one, the red hump at 2.2 MHz is the station, folded down. Most of the thin peaks come
from the chip, such as those of its clock at 1 MHz and 2 MHz and the one on top of the station, or
from the oscilloscope itself. The gray humps are the rest of what the probe picks up, folded down
too. The scale is in dB: every 20 dB up is ten times more.

The lower plot is what the program gets from the red hump when it follows how its frequency moves,
which is called demodulating it. Up to 15 kHz is the music, the left speaker's sound plus the right
one's. Around 38 kHz is the part that makes it stereo, left minus right, which the program leaves
out. The thin line alone between them, at 19 kHz, is the pilot, a tone that a stereo station sends
all the time [35]. Noise has no such line. Here the pilot is 60 dB (1,000 times) above the middle
level around it, so this is a real station.

From the `rfsnitch` folder, with the frequency of a strong local FM station in place of 87.8:

```
venv\Scripts\python parasite_radio.py --station 87.8
```

It finds the oscilloscope over USB, as spa.py does. The LAN is better here: a record of 2.8 s came
in over it in 2.4 s, and over USB in 3.4 s one day and 19 s one night. If your oscilloscope is on
the LAN, add `--scope` and its address ("Over the LAN"). You hear each record, then a few seconds of
silence while the next one comes in. For each record the program prints a line like this one of
ours:

```
record 1: 87.8 MHz, 2800 ms of audio, the stereo pilot 55 dB above the rest
```

The last number says whether you have a station: at 55 dB the pilot is about 560 times the middle
level around it. In two runs on our first board it was 51 dB to 56 dB. Under 20 dB it may be only
noise, and the program says so: check that the ground lead hangs free and the tip is on T.VCC, or
try a stronger station. A mono station has no pilot, so it comes out low too. Ctrl+C stops the
program.

- `--wav radio.wav` keeps all the sound in a file.
- `--time-per-div` sets the length of each record: 0.2, the default, gives 2.8 s, 0.1 gives 1.4 s
  and 0.5 gives 7 s. We liked 0.2 best.
- Some stations fold too close to 0 Hz or to half the sample rate, and the program stops and says
  so. At 0.2 they are the ones within 0.1 MHz of 87.5, 90, 92.5 MHz and so on, every 2.5 MHz. At 0.1
  they are every 5 MHz (90, 95, 100 and 105 MHz), and at 0.5 every 1 MHz. Pick another station, or
  try `--time-per-div 0.1`.
- Without `--station` the program takes the place with the clearest pilot. Several stations can fold
  onto the same place, and the samples cannot tell them apart. So it prints all their frequencies,
  and it may not play the one you want.
- `--deemphasis 75` undoes the boost of the high notes where stations use 75 µs, as in the United
  States [35]. The default, 50 µs, is Europe's.

The sound plays through winsound on Windows, aplay on Linux and afplay on macOS; we have tried only
Windows.

## <a id="next-to-the-pickup-on-the-fourth-board"></a>The setups side by side

This part is optional: it helps you choose how to measure after the lessons. On one board, our
fourth ("Our boards, by number"), we ran both attacks with eight setups. Four of them measure one
end of the shunt against GND: the 10X probe with its long clip, the same probe with its ground
spring, a coax cable from X1, and NewAE's CW502 amplifier on X1. The other four measure across the
shunt: our pickup with no amplifier, our pickup with its 32 dB amplifier module, our pickup with the
CW502, and NewAE's CW501, a differential probe. Each setup ran with a quiet supply (the LED of
"Noise on purpose: the LED" off) and with a noisy one (the LED blinking at 100 kHz). This came out:

- With the LED blinking, only the four setups across the shunt still found the password in 271
  captures in every run, the fewest that spa.py can take. The four against GND needed 501 captures
  or more. Through one of them, the CW502 on X1, two runs had no password after 20 minutes.
- With the LED off, the coax cable took as few captures as the pickup in these runs. So with a quiet
  supply you can try the cable first: the pickup needs one like it too.
- An amplifier after the pickup made the trace bigger and its noise with it. No attack got faster.
- With the LED off, the 10X probe needed the most captures for the password. These runs put it at a
  disadvantage: all eight setups had a 10 Ω shunt, the pickup's size, and through the probe spa.py
  does better on the kit's 51 Ω ("The shunt's size"). With 51 Ω on this same board, the lesson's
  spa.py command took 271 to 579 captures in twenty runs, ten with the LED off and ten with it
  blinking ("More captures through the 10X probe"). cpa.py, with no `--low-pass`, needed medians of
  250 to 300 captures with the LED off, and of 300 to 350 with it blinking. So do not judge the
  bench of the lessons by the probe's rows below.

In the chart each setup has a row, and the further left its marks are, the fewer captures it needed.
A bar goes from the lowest run to the highest. A dot means that every run that worked gave the same
number, and each cross is a run that found no key. Orange is with the LED blinking. In the left
panel, for the password, the orange stays at 271 only for the four setups across the shunt:

![Captures that each of the eight setups needed, with a quiet and with a noisy supply](docs/img/setups_compare.png)

You can stop here: "What to buy first" says which setup to get. Before you run one, look up two
things below: its options, in the next table, and when to add `--low-pass`, in the list after the
results. The rest says how we measured, and has all the numbers.

In all eight setups the same chip ran the firmware of the lessons, at 8 MHz and 3.3 V, with the
trigger probe as in the lessons. R1's receptacles held a 10 Ω shunt that plugs in ("Plug-in shunts")
or our pickup with its own 10 Ω ("Our pickup"). JP2 had no jumper: X1 got T.VCC's changes through
the 100 nF C0G capacitor that this board has under JP2. C1 is the only capacitor on the supply after
R5, so the LED makes that supply climb and fall much more than a kit's ("Noise on purpose: the
LED"). The eight setups, and the options each took:

| | What it measures | How | Channel 1 | Options of spa.py and cpa.py |
|---|---|---|---|---|
| 10X probe, long clip | T.VCC against GND | The probe of the lessons, its hook on JP2's pin 2, which joins T.VCC, and its long ground clip on the GND test point next to the RST button | 1 MΩ, no terminator | `--probe` |
| 10X probe, spring | T.VCC against GND | The same probe on JP2's pin 2, its ground spring on a GND pin of JP2 | 1 MΩ, no terminator | `--probe` |
| Coax cable from X1 | T.VCC against GND | A coax cable from X1, with no amplifier. On a kit, first put a jumper on JP2's pins 2 and 4 ("Less noise: a ground spring or a coax cable"): this board has a capacitor there in its place | 1 MΩ, no terminator | `--coax`, with `--volts-per-div 0.05` while the LED blinked |
| CW502 on X1 | T.VCC against GND | NewAE's CW502 amplifier on X1, only on a board with that capacitor, which the kit does not have ("NewAE's CW502 amplifier", below) | Through the 50 Ω terminator | none |
| Pickup, no amplifier | Across the shunt | Our pickup with no amplifier ("The pickup with no amplifier") | Through the 50 Ω terminator | `--volts-per-div 0.02` |
| Pickup and 32 dB module | Across the shunt | Our pickup and its amplifier ("What the pickup needs") | Through the 50 Ω terminator | none |
| Pickup and CW502 | Across the shunt | Our pickup and the CW502 | Through the 50 Ω terminator | `--volts-per-div 0.05` |
| CW501 | Across the shunt | NewAE's CW501 on JP2's pins 1 and 2 ("A differential probe: NewAE's CW501") | 1 MΩ, no terminator | none |

With the CW502 on X1, a capacitor with no transformer feeds the amplifier: the case that "The
transformer" compares with the pickup.

How to read the two tables of results:

- Signal over noise: how tall the chip's pattern is, divided by the noise of one capture, as in "How
  to read our numbers". At 72 the pattern is 72 times as tall as the noise, so a bigger number is
  better. The two numbers are from our two passes: a pass here is one time through all eight setups.
- spa.py, captures: how many captures a run took to find the password. Fewer is better, and 271 is
  the fewest it can take for this password, with M = 1 at every position ("Run the SPA yourself"):
  each of those runs took 40 s to 42 s. "271 each" means that every run took 271. The sigmas next to
  it say how clearly those runs found it: the lowest and the highest that a right character reached,
  the first sigma of its position line. Higher is better, and spa.py asks for more than 5.
- cpa.py, captures for the key: fewer is better. Each number is the median over 20 random orders of
  one run's 1,000 captures, with cpa.py's default of an attack every 50 captures, as in "How many
  captures". "No key" means that half of the orders or more never found it.
- Low-pass afterwards: the same count, with the filter of `--low-pass` put on the saved captures.
- In the long clip's cells, what comes before "then" is the first pass, and what follows it the
  second.

Do not rank two setups by a small difference: another 20 random orders can move a median by 50
captures, and one above 400 by 100 or more.

| LED off | Signal over noise | spa.py, captures | spa.py `--low-pass`, captures | cpa.py, captures for the key | Low-pass afterwards |
|---|---|---|---|---|---|
| 10X probe, long clip | 18 and 8 | 2,271, first pass only | 807 to 1,041, then 2,431 to 5,078 | 400 and 400, then no key | 250 and 300, then 350 and 600 |
| 10X probe, spring | 31 and 30 | 579 and 581 | 271 to 811 | 200 to 225 | 200 to 225 |
| Coax cable from X1 | 54 and 53 | 271 each, 9.0 to 13.5 sigma | 271 each, 25.4 to 51.6 sigma | 100 to 150 | 150 each |
| CW502 on X1 | 72 and 71 | 271 each, 33.6 to 59.2 sigma | 271 each, 23.8 to 48.5 sigma | 100 to 150 | 150 to 175 |
| Pickup, no amplifier | 71 and 72 | 271 each, 34.5 to 47.2 sigma | 271 each, 23.1 to 56.3 sigma | 150 to 200 | 150 to 225 |
| Pickup and 32 dB module | 72 and 66 | 271 each, 18.4 to 55.1 sigma | 271 each, 21.5 to 44.1 sigma | 150 to 250 | 200 to 250 |
| Pickup and CW502 | 65 and 58 | 271 each, 13.9 to 39.1 sigma | 271 each, 23.8 to 40.8 sigma | 150 to 200 | 150 to 250 |
| CW501 | 70 and 69 | 271 each, 30.5 to 58.5 sigma | 271 each, 22.7 to 40.3 sigma | 100 to 150 | 150 each |

| LED at 100 kHz | Signal over noise | spa.py, captures | spa.py `--low-pass`, captures | cpa.py, captures for the key | Low-pass afterwards |
|---|---|---|---|---|---|
| 10X probe, long clip | 15 and 8 | 2,427, first pass only | 961 to 1,382, then 3,743 to 4,445 | 625 and 675, then no key | 475 and 600, then 450 and no key |
| 10X probe, spring | 23 and 21 | 501 and 1,195 | 1,043 to 1,197 | 300 to 350 | 350 to 400 |
| Coax cable from X1 | 28 and 28 | 501 and 579 | 503 to 579 | 200 each | 300 to 325 |
| CW502 on X1 | 13 and 13 | no password in 20 minutes, twice | 1,959 to 4,283 | 775 and 800, no key in the other two | 875 and 675, no key in the other two |
| Pickup, no amplifier | 61 and 62 | 271 each, 18.1 to 26.5 sigma | 271 each, 15.7 to 29.4 sigma | 150 each | 150 each |
| Pickup and 32 dB module | 57 and 50 | 271 each, 12.7 to 23.0 sigma | 271 each, 14.0 to 29.4 sigma | 150 to 250 | 150 to 300 |
| Pickup and CW502 | 51 and 49 | 271 each, 12.7 to 20.0 sigma | 271 each, 12.6 to 27.6 sigma | 200 to 225 | 250 each |
| CW501 | 48 and 51 | 271 each, 14.6 to 20.8 sigma | 271 each, 15.7 to 29.9 sigma | 150 each | 150 to 175 |

With the LED off, every setup except the 10X probe found the password in 271 captures, with and
without `--low-pass`. Their signal over noise was 53 to 72, and the 10X probe's 8 to 31.

At JP2's pin 2 the probe saw about as much signal as the coax cable saw at X1: 64 mV to 80 mV from
the lowest to the highest point, and 69 mV and 71 mV through the cable. But each capture had more
noise: 2.1 mV to 8.8 mV rms through the probe, and 1.3 mV through the cable. The probe divides the
chip's signal by 10 before the oscilloscope adds its own noise, and its long clip picks up radio
("What the probe sees", "Less noise: a ground spring or a coax cable"). With the spring, most of its
noise was the oscilloscope's own, at the 0.1 V a division that `--probe` sets. At 0.05 V a division
the oscilloscope adds half as much noise or less. But in a run on our first board a few samples
clipped at that scale, and we have not run these rows with it.

With the LED blinking, the four setups across the shunt still found the password in 271 captures in
every run, at a signal over noise of 48 to 62. The four against GND had only 8 to 28, and all of
them needed more captures. The coax cable took 501 to 579, at M = 2, and the 10X probe 501 to 4,445.
The CW502 on X1 took 1,959 to 4,283 with `--low-pass`. Without the option, its two runs reached our
limit of 20 minutes: by then each had found five of the seven characters, at M = 32.

The reason is the supply. The LED makes all of it climb and fall, and both ends of the shunt move
together ("What the LED does"). A setup against GND sees that whole movement. A setup across the
shunt sees only the difference between the two ends. So all it gets from the LED is the small extra
current that the movement pushes through the shunt ("The LED's mountains through the CW501"). "The
transformer" has a picture of one setup of each kind, from these runs.

Connected after the pickup, the same CW502 stayed at 271 captures. On X1 we think the LED's wave
also took it to its limit ("NewAE's CW502 amplifier"). There the signal came out 31 % smaller with
the LED blinking than with the LED off, and in the other setups only 4 % to 11 % smaller. The chip's
peaks through it were also about a third smaller while the LED's wave was at its top or its bottom
than in its middle. In the other setups the peaks kept their size.

The coax cable ran at 0.05 V a division with the LED blinking, because at the 0.02 V of `--coax` the
LED's wave went past the edges of channel 1's window. That larger scale adds more of the
oscilloscope's own noise ("A bigger shunt: more signal, and more noise").

With all 1,000 captures, cpa.py found the key in 58 of its 64 runs. The other six are the four runs
of the long clip's second pass, and two of the four runs of the CW502 on X1 with the LED blinking.
Each run took 159 s to 164 s. By the medians of the tables, with the LED off the coax cable, the
CW501 and the CW502 on X1 needed the fewest captures, 100 to 150. With the LED blinking, the setups
across the shunt needed 150 to 250, the coax cable 200, and the others 300 or more.

These runs also say when to add `--low-pass`:

- With the 10X probe's long clip, always, to both programs. Put on the saved captures afterwards,
  its filter cut three of the four cpa.py runs of the first pass by 100 to 150 captures. In the
  second pass, where no run had found the key, three of the four then found it, with 350 to 600.
- With the ground spring it made no clear difference.
- With the coax cable, add it to spa.py. With the LED off, every run with it took 271 captures.
  Without it the two runs of the table took 271 too, but two later ones took 425 and 540 ("A bigger
  shunt: more signal, and more noise"). Leave it off for cpa.py, which in these runs needed as many
  captures with it or more.
- With the pickup and with the CW501, leave it off. spa.py already takes the fewest captures, and
  cpa.py's counts in the tables did not come down.

A bigger signal over noise does not always mean fewer captures for the key. With the LED off, the
coax cable, at 54 and 53, needed 100 to 150, and the pickup with its module, at 72 and 66, needed
150 to 250. The two attacks use different things. The SPA compares traces over 8 µs, so a tall,
clean pattern helps it. The CPA uses only the small part of the trace that goes up and down with one
byte, and the right guess's |r| tells how big that part is compared with the rest. The whole key
usually waits for the byte that leaks least, byte 1 in both setups. With the LED off and all 1,000
captures, its right guess reached an |r| of 0.448 to 0.475 through the cable, and of 0.340 to 0.412
through the pickup and its module. A byte with a larger |r| comes out with fewer captures ("How many
captures"), so the cable needed fewer.

<details>
<summary>For readers of the books: the signal-to-noise ratio, SNR</summary>

The books on side channels call another number the signal-to-noise ratio, SNR. The signal over noise
of our tables measures the whole pattern. The SNR looks at one moment of the trace and at one byte:
it is the variance that the byte causes, divided by the variance of everything else. The variance is
the square of the standard deviation.

cpa.py predicts only the count of 1 bits, so it uses only the part of the byte's variance that
follows the count. From the right guess's r, that part divided by all the rest is r² / (1 - r²).
With r = 0.4 it is 0.16 / 0.84 = 0.19. Byte 1's ratio was 0.25 to 0.29 through the cable, and 0.13
to 0.20 through the pickup and its module. Of the other 15 bytes, seven had a higher ratio through
the pickup in every run, three through the cable, and in five the runs overlap.

</details>

Connected after the pickup, an amplifier made the signal bigger, and the noise by about the same
factor. With the LED off, the 32 dB module made the signal 21 to 22 times bigger and the noise 22 to
23 times. The CW502 made the signal 5.2 to 5.3 times bigger and the noise 5.7 to 6.5 times. So the
signal over noise stayed at 58 to 72, with an amplifier or without. With the LED off and without
`--low-pass`, the lowest sigma of any position was 34.5 with no amplifier, 18.4 with the module and
13.9 with the CW502, all far above the 5 that spa.py asks for. With `--low-pass` the three gave 21.5
to 56.3 sigma.

The numbers also changed from one pass to the other: one more reason not to choose between two
setups with close numbers. We put each setup on the board only twice, and the pickup with no
amplifier once. The long clip's numbers changed the most. With the LED off and `--low-pass`, and
with the same probe, clip and pin, spa.py took 807 to 1,041 captures in the first pass and 2,431 to
5,078 in the second. None of the long clip's four cpa.py runs of that pass found the key with 1,000
captures. The captures of the second pass, not filtered and not lined up, had twice as much of the
FM band: 9.3 mV rms, and 4.5 mV in the first. They also had more of the bursts of noise that the
folded part below describes. So if your probe suddenly needs thousands of captures, the cause can be
the noise of that day.

<details>
<summary>For the curious: how we ran the eight setups, why the two passes differ, and another filter for the coax cable</summary>

- The order: the 10X probe with its long clip, then with its spring, the CW501, the CW502 on X1, the
  coax cable, and the pickup with its module, with the CW502 and with no amplifier. Then all of them
  again in the reverse order, so that a change that builds up slowly on the bench would fall on all
  of them alike. The pickup with no amplifier, last in one pass and first in the next, stayed in
  place for both. The two passes took 33.5 hours.
- At each setup we did the same with the LED off and with it blinking. We took 64 captures of the
  wrong password "0". We ran spa.py once without `--low-pass` and three times with it. With the long
  clip, spa.py ran without the option in the first pass only. We ran cpa.py twice with
  `--traces 1000 --every 1000`, so that it took 1,000 captures and then attacked once.
- The signal over noise comes from those 64 captures. The signal is the height of their average,
  from its lowest to its highest point. The noise is the rms distance of a typical capture from that
  average. Both are from 2.6 µs to 8 µs after the trigger, after the high-pass filter, with the
  captures lined up with their average.
- Three runs through the pickup stopped: spa.py twice, because the trigger probe was loose, and
  cpa.py once, when a USB hub lost its connection to the PC. We ran each of those setups again from
  its start and count only the new runs ("Setup problems we met").

Through the long clip, spa.py needed many captures even with `--low-pass`, which takes almost all of
the FM band out of what it scores ("The filter"). We think that bursts of noise were the cause: most
of them are at about 2.8 MHz and last about 3 µs, and `--low-pass` lets them through. The second
pass had more of them. Without `--low-pass`, the sigmas through the pickup with either amplifier
were lower in the second pass too, because more of one FM station came in, the one at 87.8 MHz
("What the probe sees"). All these numbers are with the LED off:

| | First pass | Second pass |
|---|---|---|
| Long clip, after both filters: captures, of 64, that at some moment went more than 10 mV away from their average | 13, up to 28.5 mV | 19, up to 49.8 mV |
| Ground spring: the same count | 11 | 12, up to 20 mV |
| Long clip: captures that spa.py took in 200 simulated runs | 271 to 1,388, median 581 | 1,881 to 5,104, median 2,433 |
| Pickup and 32 dB module, no `--low-pass`: sigma | 34.4 to 55.1 | 18.4 to 33.3 |
| The station in one of its captures | 3.9 mV rms | 9.1 mV rms |
| Pickup and CW502, no `--low-pass`: sigma | 17.7 to 39.1 | 13.9 to 18.4 |
| The station in one of its captures | 2.0 mV rms | 3.0 mV rms |

The simulated runs used the noise of the long clip's captures. Without the captures that the first
row counts, every one of those runs took 271. We do not know where the bursts come from. Through the
coax cable and the pickup with no amplifier, no capture went more than 10 mV away. That pickup
stayed in place between the passes, and without `--low-pass` it held at 34.5 to 47.2 sigma. Through
the amplifiers, the two passes gave about the same with `--low-pass`, and also with the station
taken out of the averages that spa.py saved.

After the second pass, the same morning, we measured the same board and chip through the coax cable
from X1 with 10 Ω, 22 Ω and 51 Ω shunts, and through our pickup three ways: with no amplifier, with
the 10 dB attenuator and the module, and with the module and no attenuator, all with the LED taken
out. "A bigger shunt: more signal, and more noise", "The pickup at 16 MHz and 5 V" and "Both clocks
side by side" have those runs.

With another filter, the coax cable would probably need as few captures for the password as the
pickup, also with the LED blinking. The high-pass filter starts at 0.5 MHz and leaves some of the
LED's movement in: about 1.5 mV rms under 1 MHz in a typical capture through the cable, and 0.1 mV
with the LED off. In a simulation of spa.py with `--low-pass`, on the noise of the 64 captures that
each pass took through the cable with the LED blinking, the medians were 579 and 541 captures, close
to the real runs. With a high-pass filter from 1 MHz, every simulated run took 271. We have not
tried that filter on the bench.

</details>

## At 16 MHz and 5 V, as on an Arduino UNO

The Arduino UNO is a well-known board for learning electronics. The UNO R3 carries the same chip as
our board, the ATmega328P, and runs it faster and from a higher voltage: 16 MHz and 5 V. (The UNO R4
has another chip.) Do the attacks still work there? On our fourth board, with a 16 MHz crystal and
5 V, they did: every run found the password or the key.

You can read this part without doing it: the lessons and the pickup need only 8 MHz and 3.3 V. To do
this part, you need a 16 MHz crystal and a 4.7 Ω shunt, a size that we have not tried ("What
changes"). **At 5 V a Notduino as the kit builds it goes past a limit of the chip's data sheet, and
past it the chip may be damaged for good** ("What changes"). On our fourth board all our runs at 5 V
went past it. Its chip survived, but that is one chip.

If you have an Arduino UNO, it cannot take the Notduino's place as it is: it has no shunt. "An
Arduino UNO clone with the ATmega328P in TQFP-32", in "Real targets", says how to fit one to a
clone. We have not run this repository's spa.py and cpa.py on an UNO.

We ran both attacks on our fourth board at 8 MHz and 3.3 V. Then we gave it a 16 MHz crystal and
5 V, and ran them again with the 16 MHz builds. "Both clocks side by side", at the end of this part,
compares the two. We measured:

- through the coax cable from X1, with shunts of 10, 22 and 51 Ω;
- through the pickup, with and without its amplifier;
- through a 10X probe, at 16 MHz only, with the 22 Ω and the 10 Ω shunts.

Each setup ran spa.py four times and cpa.py four times: without `--low-pass`, with it twice, then
without it again. Each cpa.py run took 1,000 captures and attacked once, at the end
(`--traces 1000 --every 1000`). On that board a 100 nF capacitor under JP2 ("Our boards, by number")
replaces the jumper of "Less noise: a ground spring or a coax cable", so the cable gets T.VCC's
changes and none of its steady voltage. The LED of "Noise on purpose: the LED" was taken out for
every run, and we did not try it at 5 V. The red LED lit in the photos is the board's power LED.

### Plug-in shunts

You need this section only to compare several shunts on one board, or for a plug-in pickup like
ours. A pickup soldered across R1 needs none of it. This is how we made our shunts plug in, as a
quick hack:

![A plug-in shunt, step by step, with a red cross on a jumper in photo 6](docs/img/shunt_plug_steps.jpg)

1. With your safety glasses on, take a spare LED and cut off its two legs: you need only the legs.
   In our receptacles they hold better than the resistor's own legs. Check that they fit yours: ours
   take legs 0.38 mm to 0.64 mm across [34]. Solder one LED leg to each leg of the resistor, and
   keep everything as short as you can.
2. Cover the joints and the body with a resin that sets under ultraviolet light, and set it with a
   UV lamp, so that nothing moves. Do not look into the lamp, and keep the resin off your skin
   until it has set.
3. Write the value on the resin with a permanent marker.
4. Cover the writing with clear tape, and put superglue on the tape, so that isopropyl alcohol, used
   to clean boards, does not wipe the marker off.
5. Photo 5 shows ours, finished: 10 Ω, 22 Ω and 51 Ω.
6. Unplug the serial adapter and take the probes off the board. With your safety glasses on, take R1
   out ("Take a part out"), and solder a pin receptacle in each of its two holes, the receptacles of
   "A second board, with only C1 on its supply". Then put the probes back on. A shunt now plugs into
   R1's place. Unplug the serial adapter each time before you change a shunt: with R1's place empty
   and the power on, the chip's VCC pin gets no supply but AVCC still does, and the data sheet asks
   that AVCC stay within 0.3 V of VCC [9]. The red cross in photo 6 marks a jumper on JP2's pins 2
   and 4. Only the coax cable of "Less noise: a ground spring or a coax cable" needs it: without
   that cable, leave it off.
7. Check each shunt after you plug it in. Plug the serial adapter back in. With the firmware
   running, put the multimeter on DC volts across JP2's pins 1 and 2, R1's two ends. Divide the
   reading by the shunt's value: millivolts divided by ohms give milliamperes, the current into the
   chip's VCC pin. On our fourth board, at 8 MHz and 3.3 V, the 10 Ω shunt read 26.13 mV:
   26.13 mV / 10 Ω = 2.6 mA. The 22 Ω one read 57.10 mV and the 51 Ω one 128.6 mV: 2.6 mA and
   2.5 mA. If the reading keeps changing, or the current is far from what your other shunts give,
   the shunt may be loose. Unplug the serial adapter, push the shunt all the way in, plug the
   adapter back in and read again.

The receptacles and the extra legs add a little resistance of their own and act a little like a
coil ("The coil"), and a contact that moves will change what you measure. They are fine for
comparing shunts on the bench. For a board you keep, solder the shunt.

### What changes

On our fourth board:

| | The lessons: 8 MHz, 3.3 V | 16 MHz, 5 V |
|---|---|---|
| One tick of the clock | 125 ns | 62.5 ns |
| Each right character in the SPA shows up | 1.25 µs later | 0.625 µs later |
| The supply the chip needs | 2.4 V or more | 3.8 V or more |
| The current into its VCC pin | 2.5 mA to 2.6 mA | 8.2 mA with the 10 Ω shunt |
| The signal through the coax cable, 10 Ω shunt | 73 mV | 130 mV |
| Captures for the whole key (median), pickup with no amplifier and no `--low-pass` | 150 | 100 |

The clock is twice as fast, so each step of the program takes half the time. The chip takes about
three times the current, and its trace is taller. In most of our setups the CPA needed fewer
captures: cpa.py records 70 µs at both clocks, and at 16 MHz the chip gets twice as far in that time
("Both clocks side by side").

If NewAE's CW502 amplifier is on X1, take it off first, with the board still on, as "NewAE's CW502
amplifier" says. Then unplug all the USB cables, first an amplifier's, then the serial adapter, and
take the probes off the board. Take your pickup off too, with its amplifier, coax cable and 50 Ω
terminator. A pickup soldered to R1 comes out with R1, below. If you used our PCB, take its three
wires off JP2, and put the adapter's VCC wire back on JP4 pin 2 if it is off: the 4.7 Ω shunt below
goes in R1's empty place. Then change these, in this order:

- The crystal at Q1: 16 MHz in place of 8 MHz. With your safety glasses on, take the old one out
  ("Take a part out"). If it comes out whole, keep it: you need an 8 MHz crystal to go back. Then
  solder in the new one. Or solder pin receptacles in the holes, so that a crystal plugs in and
  comes out, as on our second and fourth boards (a photo in "Noise on purpose: the LED" shows the
  second's). The fuses of "A new chip" and the two 22 pF capacitors, C8 and C9, stay as they are:
  lfuse 0xFF works with a crystal of 8 MHz to 16 MHz, and 12 pF to 22 pF suit both [9].
- The supply: 5 V in place of 3.3 V, since 3.3 V is below the 3.8 V that the chip needs at 16 MHz
  ("The shunt's size"). First put a 4.7 Ω shunt in R1's place: take R1 out and solder the new one
  in, as with the crystal, or make the new one plug in (steps 1 to 6 of "Plug-in shunts", with the
  probes left off). At 5 V the kit's 51 Ω, our 22 Ω and even our 10 Ω take too much of the supply:
  the text after this list says why. Then, with the adapter still unplugged, move the jumper inside
  its case from the two pins marked 3V3 to the two pins next to them, marked 5V0 ("The serial
  adapter"). With its jumper there, the adapter feeds 5 V to JP4 pin 2, although the board marks
  that pin 3V3, and its TX and DTR pins go up to 5 V too. Leave the board's 20-pin connector empty
  ("A new chip"). Before you go back to 8 MHz, unplug the adapter and move its jumper back to 3V3.
- The firmware: `password_16mhz.hex` and `aes_16mhz.hex`. Each build talks at 38400 baud only on the
  crystal it was made for.
- The bootloader: optiboot is built for 16 MHz and 115200 baud [19], so at 16 MHz avrdude reaches it
  at 115200, as on an Arduino UNO. Before you plug the adapter back in, read the two rules after
  this list. Then plug it in and type this in the `rfsnitch` folder, with your port in place of
  COM5:

  ```
  avrdude -c arduino -P COM5 -b 115200 -p m328p -D -U flash:w:firmware\password\password_16mhz.hex:i
  ```

  It worked if the last lines are those of "Load the firmware". On Linux and macOS, write the
  folders as "If you use Linux or macOS" says. With no bootloader, use the USBasp command of "Load
  the firmware" with `password_16mhz.hex`: its lfuse suits both crystals.

At 5 V two rules of the chip's data sheet matter [9]:

- The 0.5 V rule: no pin may be more than 0.5 V above VCC, the chip's supply. This is an absolute
  maximum rating: past it, the data sheet warns, the chip may be damaged for good. RESET is the
  exception. It takes up to 13 V, so DTR's 5 V does it no harm.
- The 0.3 V rule: AVCC, the chip's other supply pin, must stay within 0.3 V of VCC.

The pin to watch is RX. The adapter's TX drives it at the 5 V of JP4 pin 2, while VCC gets less,
because R5 and the shunt each take a share. Inside the chip, a diode, a part that lets current
through one way only, joins RX to VCC to protect that pin [9]. If RX goes too far above VCC, current
runs from the adapter's TX through that diode into the chip's supply. We think we saw it with the
51 Ω shunt: TX was 0.685 V above T.VCC, and read 79 mV less than JP4 pin 2, a sign that it was
giving current. With the 10 Ω shunt TX was about 0.52 V above T.VCC, and read only 2 mV less than
JP4 pin 2.

AVCC comes from R1's supply end ("The board"), so it is higher than VCC by what the shunt takes.

These are the sums for our fourth board, where the chip took 8.2 mA with the 10 Ω shunt:

- R5, 51 Ω as in the kit, and the contacts took 0.44 V.
- The 10 Ω shunt took 8.2 mA × 10 Ω = 0.08 V. So T.VCC was 0.44 V + 0.08 V = 0.52 V below JP4 pin 2,
  a little past the 0.5 V rule.
- A 4.7 Ω shunt would take 8.2 mA × 4.7 Ω = 0.04 V, and T.VCC would be about 0.48 V below, just
  inside the rule. This is a calculation: we have not tried that shunt. By the model of "A bigger
  shunt: more signal, and more noise" it would give about three quarters of the 10 Ω's signal.

The drawing shows these voltages with the 10 Ω shunt. Set to 5 V, our adapter gave 5.2 V. RX gets
all of that, and VCC only 4.68 V:

![At 5 V: what three pins of the chip get](docs/img/concept_5v.png)

So at 5 V use a 4.7 Ω shunt, and know that it may not be enough:

- With 4.7 Ω, a chip that takes about 5 % more current than ours breaks the rule. By the data
  sheet's plots a typical chip takes about 7 % more than ours at 16 MHz [9].
- The sums use the average current. Each jump of the current pulls T.VCC lower for a moment: with
  the 10 Ω shunt it dipped more than 0.1 V below its average.

If you do not want to risk your chip, stay at 3.3 V and 8 MHz. On our fourth board all our runs at
5 V broke the 0.5 V rule ("Check the supply and the clock" has the readings). We ran them to compare
the setups, and we knew that we risked the chip.

### Check the supply and the clock

Use a multimeter set to DC volts. The oscilloscope is too rough here: at 2 V a division, ours gave
four readings of T.VCC in a row that were up to 0.12 V apart. With the adapter at 5 V, the firmware
running and the probes still off the board:

1. Put the black lead on the GND test point and the red one on the T.+3.3V test point, which is the
   same point as JP4 pin 2. It has 5 V now, whatever its name says. Keep the tip off JP4 itself: the
   pin next to pin 2 is GND, and a tip that touches both shorts the 5 V. Write the reading down.
2. Move the red lead to T.VCC. It may read at most 0.5 V less than step 1: if that was 5.2 V, T.VCC
   must read 4.7 V or more. It must also read at least 3.8 V, what the chip needs at 16 MHz, with a
   little to spare.
3. Put the two leads across the shunt, on JP2's pins 1 and 2. It must read under 0.3 V.

If step 2 or step 3 fails, unplug the adapter, fit a smaller shunt ("Plug-in shunts"), plug the
adapter back in and read again. Below 4.7 Ω that helps little: on our fourth board it would raise
T.VCC by 0.04 V at most, because R5 and the contacts still take 0.44 V ("What changes"). If that is
not enough, go back to 3.3 V and 8 MHz.

The multimeter shows the average and hides the short dips below it. So even when step 2 passes with
the 4.7 Ω shunt, by our calculation those dips would take the chip past the 0.5 V rule for moments.
The chip's reset at low voltage does not stop a chip that gets less than 3.8 V: it acts only below
2.5 V to 2.9 V ("The shunt's size"). Take the three readings before each run, since JP4 pin 2 moves
with the USB hub's own supply ("USB, supplies and the other devices"). After the first run the
probes can stay on for these readings.

This is what we read on our fourth board at 16 MHz, with the serial adapter in a USB hub. We read
T.VCC on JP2's pin 2, the same point:

| Shunt | JP4 pin 2 | T.VCC | T.VCC is lower by (limit 0.5 V) | Across the shunt (limit 0.3 V) |
|---|---|---|---|---|
| 10 Ω, plugged in | 5.2 V | 4.68 V | 0.52 V | 81.9 mV, so the chip's VCC pin took 8.2 mA |
| 10 Ω, in our pickup | 5.02 V | 4.43 V | 0.59 V | not measured |
| 22 Ω | 5.2 V | 4.6 V | 0.6 V | 171.5 mV |
| 51 Ω | 5.202 V | 4.438 V | 0.764 V | 371.4 mV |

All four break the 0.5 V rule, and the 51 Ω shunt breaks the 0.3 V rule too. Our chip still loaded
its firmware and answered, and both attacks worked in every run, but past its limits the data sheet
promises nothing.

When the hub had lost its own supply, JP4 pin 2 read 5.02 V with the plug-in 10 Ω shunt too, and
T.VCC 4.52 V, 0.5 V lower ("USB, supplies and the other devices"). So at the same 5.02 V our pickup
took 0.09 V more than that shunt, and we have not measured where it goes. By our calculation a 4.7 Ω
shunt in the pickup would still leave T.VCC about 0.56 V below JP4 pin 2.

A build answers at 38400 baud only on the crystal it was made for, so its answers show that build
and crystal match ("Check the chip" says how to see them). optiboot is one build for both clocks, so
the speed that avrdude needs shows the clock: 115200 at 16 MHz, 57600 at 8 MHz.

The commands of the lessons stay the same: spa.py and cpa.py need no option for the clock. After the
readings, unplug the adapter and put the probes on as "The probes" says. The 3.0 V to 3.3 V that it
asks of T.VCC is for the lessons: your readings take the place of that check. Plug the adapter back
in, and the oscilloscope if you unplugged it too, and run the lesson's command. For the key, load
`aes_16mhz.hex` from `firmware\aes` in the same way as the password build. "The 10X probe at 16 MHz"
says how many captures we needed.

In the SPA, each right character keeps the chip busy 10 ticks longer ("The password check"):
0.625 µs at 16 MHz, and 1.25 µs at 8 MHz.

![Each right character at 8 MHz and at 16 MHz](docs/img/fast_1_each_character.png)

These captures came through the coax cable from X1 with the 22 Ω shunt, without `--low-pass`. The
board and the firmware source were the same, and at both clocks spa.py took every character at M
= 1. Each line is one capture of a right prefix minus one capture of its reference. Mind the scale
bars: 50 mV at 8 MHz, 100 mV at 16 MHz. At 8 MHz the first black mark is at 3.5 µs. You might expect
half of that at 16 MHz, since the chip works twice as fast. It is at 2.75 µs, because the check
starts after the trigger pulse, and that pulse is about as long at both clocks: 34 ticks, 2.125 µs,
at 16 MHz, and 2.25 µs at 8 MHz ("The trigger").

### A bigger shunt: more signal, and more noise

Through the coax cable, a bigger shunt made a bigger signal, but the noise grew with it. With a
shunt five times bigger, 51 Ω in place of 10 Ω, the signal was only 1.5 to 1.6 times bigger, at both
clocks. The CPA gained nothing from it, and the SPA gained only without `--low-pass`. The 10X probe
is another case: it divides the signal by 10 before the oscilloscope adds its own noise, and spa.py
needed fewer captures through it with the kit's 51 Ω than with 10 Ω ("More captures through the 10X
probe"). So at 3.3 V keep the 51 Ω for the probe, and at 5 V use 4.7 Ω ("What changes"). For the
pickup 10 Ω is enough, and it leaves the chip more of its supply ("The shunt's size"). That is all
you need to choose a shunt. The rest of this section has the measurements behind it.

We measured through the coax cable from X1 (`--coax`) and changed the shunt ("Plug-in shunts"); at
8 MHz we moved nothing else. How to read the table:

- Signal is the height of the average of 64 captures of the attempt "0", from its lowest to its
  highest point. Noise is how far one capture is from that average, in rms. Both are from 2.6 µs to
  8 µs, after the high-pass filter, with the captures lined up. Compare the noise only between rows
  of the same clock: at 16 MHz we used a larger scale, which adds noise of its own.
- In the SPA columns, higher is better. Each cell gives the lowest and the highest of the leader's
  sigmas, the first sigma of each position line, in two runs. Every run found the password at M = 1,
  except the two at 8 MHz with the 10 Ω shunt and no `--low-pass`: their cell gives the captures
  they took.
- In the CPA columns, lower is better. Each cell gives two numbers, one for each run: how many
  captures cpa.py needed for the whole key, the median over 20 random orders of the run's 1,000
  captures, as in "How many captures".

| | Signal, lowest to highest | Noise in one capture, rms | SPA without `--low-pass`, sigma | SPA with it, sigma | CPA without `--low-pass`, captures | CPA with it, captures |
|---|---|---|---|---|---|---|
| 8 MHz, 3.3 V, 10 Ω | 73 mV | 1.5 mV | M = 2: 425 and 540 captures | 24.4 to 35.7 | 150 and 150 | 150 and 200 |
| 8 MHz, 3.3 V, 22 Ω | 92 mV | 1.8 mV | 9.3 to 16.4 | 21.5 to 34.9 | 150 and 150 | 150 and 150 |
| 8 MHz, 3.3 V, 51 Ω | 112 mV | 2.2 mV | 13.5 to 29.2 | 18.2 to 32.2 | 150 and 150 | 150 and 150 |
| 16 MHz, 5 V, 10 Ω | 130 mV | 3.2 mV | 11.0 to 18.3 | 14.5 to 23.0 | 100 and 100 | 150 and 150 |
| 16 MHz, 5 V, 22 Ω | 155 mV | 4.3 mV | 15.2 to 24.4 | 13.2 to 20.9 | 100 and 100 | 150 and 150 |
| 16 MHz, 5 V, 51 Ω | 204 mV | 4.9 mV | 15.1 to 25.6 | 14.4 to 21.5 | 175 and 150 | 150 and 150 |

The larger scale at 16 MHz was `--volts-per-div 0.05`: over their 70 µs the CPA's captures spanned
0.21 V to 0.27 V, and at `--coax`'s 0.02 V a division channel 1 holds only 0.2 V. In each capture
the oscilloscope's own noise is 1.1 mV rms at 0.05 V, and 0.45 mV at 0.02 V. The 51 Ω runs at 16 MHz
went through another cable of the same kind, because the first had broken at a connector.

The 22 Ω shunt, 2.2 times bigger than the 10 Ω one, made the signal only 1.2 to 1.3 times bigger.
The noise in the table grew about as much as the signal, so the signal over noise changed little at
each clock: about 50 at 8 MHz, 36 to 42 at 16 MHz.

Why did the signal grow so much less than the shunt? The chip holds a little charge inside, like a
small capacitor between its VCC and GND pins. On a bare ATmega328P, out of its board, two
multimeters read 1.5 nF and 1.77 nF between pins 7 and 8. "The board" says why no capacitor goes
between R1 and the chip; this one is inside the chip, where nobody can leave it out.

The chip's current changes all the time. Part of each change comes through the shunt, and part comes
from that charge. A capacitor holds back slow changes more than fast ones ("Impedance: the pickup on
the shunt"). So a slow change comes mostly through the shunt, and a bigger shunt makes its signal
bigger. A fast change comes mostly from the chip's own charge, and a bigger shunt hardly makes its
signal bigger. Slow here means 0.5 MHz to a few MHz: slower than the ticks, and faster than what the
high-pass filter takes out. The drawing shows that charge as a small tank inside the chip. The box
"work" is the rest of the chip, which takes the current. Read the top row now: the bottom row is for
"The LED's mountains through the CW501".

![The chip's own charge gives the fast changes, and the shunt sees the slow ones](docs/img/concept_own_charge.png)

Our captures show the same:

![How much more signal the 51 Ω shunt gave than the 10 Ω one](docs/img/fast_2_shunt_size.png)

The figure sorts the signal by speed: the PC takes a trace apart into its waves, slow ones and fast
ones ("A trace is many waves at once"). Each mark takes the waves of one slice, a band 1 MHz wide,
and says how many times bigger they were with the 51 Ω shunt than with the 10 Ω one. Read it from
left to right. The slow waves, near 1.5 MHz, were about 3.5 times bigger. From about 14 MHz on, they
were nearly the same.

The line is a calculation: each shunt with a capacitor of 2.2 nF beside it, the size that matches
our captures best from 1 MHz up, at both clocks. The multimeters read less on a bare chip, and we
have not measured where the rest comes from. There are two possible causes. The cable and the
oscilloscope's input are connected to T.VCC too, through the 100 nF capacitor. And a running chip
may act as a bigger capacitor than one with no power.

Why did the bigger shunts help the SPA only without `--low-pass`? The noise has two parts. The part
below 20 MHz grew with the shunt, as the signal did. We think it comes through the shunt with the
chip's current:

| Noise from 0.5 MHz to 20 MHz in one capture, before it is lined up, rms | 10 Ω | 22 Ω | 51 Ω |
|---|---|---|---|
| The chip at 8 MHz | 1.00 mV | 1.49 mV | 2.01 mV |
| The chip at 16 MHz | 2.79 mV | 4.05 mV | 4.77 mV |

The part above 20 MHz hardly changed with the shunt: 1.44 mV to 1.53 mV with the chip at 8 MHz, most
of it in the FM band, and 2.12 mV to 2.42 mV at 16 MHz. At 8 MHz we think it is the oscilloscope's
own noise and FM radio, which a bigger shunt does not make bigger. The oscilloscope's 20 MHz limit
only weakens this part, so it still counts in spa.py's score. A bigger signal is farther above it.

At 8 MHz without `--low-pass`, spa.py took every character at M = 1 with the 22 Ω and 51 Ω shunts.
With 10 Ω both runs climbed to M = 2: at M = 1 the best candidates were only 4.7 to 6.6 sigma above
the others, close to the 5 that spa.py asks for ("A score for each candidate"). `--low-pass` takes
away almost all of the noise above 20 MHz ("The filter"), so what is left belongs to the part that
grows with the shunt. With the option every shunt gave M = 1, and the 10 Ω one did at least as well
as the 51 Ω one: 24.4 to 35.7 sigma, and 18.2 to 32.2 with 51 Ω. At 16 MHz every run through the
cable found the password at M = 1, with the option or without it.

The radio changes from hour to hour, and that can decide such a run. In "The setups side by side",
the same board and cable with 10 Ω needed only M = 1 without the option, at 9.0 to 13.5 sigma. One
capture had 0.8 mV to 0.9 mV rms of the FM band in those earlier runs, and 1.0 mV to 1.3 mV in
these. With that band taken out of the averages that spa.py saved, the two sets were about the same.
We have not found why more radio came in. In the earlier runs the LED, turned off, and the Bus
Pirate 6 were still connected to the board. In these they were not.

The bigger shunt did not help the CPA. Every run found the key with its 1,000 captures, but:

- The right guesses did not correlate better. For each of the 16 bytes we took the largest |r| of
  the right guess, then the median of those 16, in the runs without `--low-pass`. At 8 MHz it was
  0.63 to 0.64 with 10 Ω, and 0.59 to 0.61 with 51 Ω. At 16 MHz it was 0.77 with 10 Ω, and 0.72 to
  0.73 with 51 Ω.
- The key did not need fewer captures, as the table shows. At 16 MHz without `--low-pass` it needed
  more with 51 Ω: 175 and 150, where the other two shunts needed 100.

At 16 MHz `--low-pass` slowed the CPA through the cable with the 10 Ω and 22 Ω shunts, from 100
captures to 150.

### The 10X probe at 16 MHz

At 16 MHz, spa.py through the 10X probe with its long ground clip needed far more captures than
through the coax cable. On our fourth board we put the probe on JP2 pin 2, the same point as T.VCC,
with its clip on the GND point by the RST button. With each shunt, first 22 Ω and then 10 Ω, we ran
spa.py with `--probe` four times:

| Shunt | spa.py without `--low-pass`, two runs | With it, two runs |
|---|---|---|
| 22 Ω | 1,195 captures in 173 s, M up to 4; 2,427 in 347 s, M up to 8 | 579 in 85 s, M up to 2; 768 in 112 s, M up to 4 |
| 10 Ω | 4,891 captures in 704 s and in 700 s, M up to 16 | 961 in 140 s and 1,197 in 173 s, M up to 4 |

Through the cable, with the same shunts, every run took 271 captures, the fewest spa.py takes. So
the probe needed at least 2 to 18 times as many, the most with the 10 Ω shunt. With the 4.7 Ω shunt
that "What changes" asks for, the signal would be smaller, so the probe may need even more: we have
not tried it.

`--low-pass` helps here too: it divided the probe's captures by 1.6 to 4.2 with the 22 Ω shunt, and
by 4.1 to 5.1 with the 10 Ω one. That may look odd, since at 16 MHz the low-pass filter keeps only
2 % of what repeats once a tick. We think spa.py still sees the check because the chip's current
also changes slowly, over many ticks.

cpa.py found the key in every run through the probe. These are the median captures for the key, one
number for each of two runs:

| | Without `--low-pass` | With it |
|---|---|---|
| 10X probe, 22 Ω | 450 and 350 | 150 and 200 |
| 10X probe, 10 Ω | 550 and 350 | 200 and 200 |
| Coax cable, 22 Ω or 10 Ω | 100 and 100 | 150 and 150 |

The probe's ground lead, the wire from the probe to its ground clip, lets the FM radio in. In the 64
captures we took before the runs with each shunt, the noise around the FM band, from 80 MHz to
110 MHz, was 8.4 mV and 9.2 mV rms through the probe, and 1.4 mV and 1.5 mV through the cable. The
signal was also smaller through the probe. Its 16 MHz line, the part at the clock's frequency, is a
smooth wave that rises and falls once each tick. Through the probe that wave had 0.86 and 0.90 of
its size through the cable.

If the signal through your probe is small, check its hook first, as "The probes" says. On our third
board a 10X probe kept 0.95, 0.68 and 0.50 of the cable's 16 MHz line in three runs: we had put its
hook on again before the second and before the third.

In five other runs there, with a probe's ground joined in five ways, the ground spring let in the
least radio, 1.0 mV rms in the FM band. The other four, with the long clip, let in 2.6 mV to 5.2 mV.
If you put a clip on a GND pin of JP2, unplug the serial adapter first, and see that the clip
touches only that pin: with the jumper on pins 2 and 4, pins 3 and 4 are at T.VCC, right next to the
GND pins 5 and 6.

### The pickup at 16 MHz and 5 V

With no amplifier and `--volts-per-div 0.02`, every SPA run at 16 MHz and 5 V found the password at
M = 1, at 14.7 to 25.0 sigma without `--low-pass` and 16.3 to 28.3 with it. The CPA needed medians
of 100 and 100 captures without the option, and 150 and 150 with it. At 5 V our pickup, with its own
10 Ω shunt, went past the 0.5 V rule of "What changes", and by our calculation a 4.7 Ω shunt in it
would too ("Check the supply and the clock"). So on the Notduino, use a pickup like ours only at
3.3 V and 8 MHz.

<details>
<summary>For the curious: the amplifier at its limit, and a 10 dB attenuator that keeps the peaks whole</summary>

The pickup's signal is too big for our amplifier, and the shape of the trace shows it. At 16 MHz,
through the pickup with no amplifier, the first `auto offset` line ended in `2.2 times the others`:
measured from the median, the peaks went up 2.2 times as far as the dips went down ("Run the SPA
yourself"). Through the amplifier, at 0.5 V a division, where channel 1 had room to spare, that line
read -0.900 V to +0.900 V, as far up as down: the amplifier had flattened the tops ("The amplifier
and the 50 Ω load"). Then we screwed a 10 dB attenuator, a small part that makes the signal smaller,
between the transformer's SMA connector and the amplifier. With it the line read -0.360 V to
+0.760 V, and `2.2 times the others` again.

The height of the trace, from its lowest to its highest point, shows it too. The table has the
median of 64 captures of the attempt "0" and, in the two rows with the amplifier, how many times
bigger it is than in the first row:

| | 8 MHz | 16 MHz |
|---|---|---|
| Pickup, no amplifier | 59 mV | 77 mV |
| Pickup, attenuator and amplifier | 708 mV, 12 times | 1,088 mV, 14 times |
| Pickup and amplifier, no attenuator | 1,400 mV, 24 times | 1,752 mV, 23 times |

Our amplifier makes a signal 31 to 32 times bigger, from 5 MHz to 10 MHz. Without the attenuator it
gave only 24 and 23 times here, so it was at its limit at both clocks.

The attacks do not need the attenuator: with it and without it, every run found the password or the
key ("Both clocks side by side"). Use one to see the peaks whole, and screw it on with all the USB
cables unplugged, the amplifier's too ("Wire it"). With it we used the default 0.2 V a division at
16 MHz, and `--volts-per-div 0.1` at 8 MHz, where cpa.py still counted 330 to 402 clipped samples in
each run. Without it we kept the default at both clocks. At 16 MHz the captures then filled 86 % to
90 % of the window, both programs said so, and cpa.py counted 20 to 28 clipped samples in each run.
`--volts-per-div 0.5` gives the window more room, but it does not take the amplifier off its limit.

![The pickup, the 10 dB attenuator and the amplifier, screwed together](docs/img/pickup_pad_lna.jpg)

The gold parts between the attenuator and the transformer's SMA connector are SMA adapters. The
photo is from our third board, of which only a corner shows at the left edge. The pickup lies beside
the board here, out of its receptacle. If yours plugs in too, put it in, as "Our pickup" says,
before you power the board.

</details>

### Both clocks side by side

Both attacks worked at both clocks. At 16 MHz the CPA needed fewer captures in four of the five
setups below, because one capture then holds twice as much of the encryption.

We used the same board and bench at both clocks, with the LED taken out and no `--low-pass`. Read
the cells as in the table of "A bigger shunt: more signal, and more noise": SPA is the lowest and
the highest sigma in two runs, at M = 1 except where the cell says M = 2, and CPA is the median
captures for the key, one number for each of two runs. For the last column we cut the 16 MHz
captures to the part of the encryption that an 8 MHz capture holds:

| | 8 MHz, 3.3 V: SPA, sigma | 8 MHz: CPA, captures | 16 MHz, 5 V: SPA, sigma | 16 MHz: CPA, captures | 16 MHz, cut: CPA, captures |
|---|---|---|---|---|---|
| Pickup, no amplifier | 26.9 to 43.4 | 150 and 150 | 14.7 to 25.0 | 100 and 100 | 150 and 150 |
| Pickup, attenuator and amplifier | 22.7 to 33.7 | 150 and 150 | 14.7 to 27.2 | 100 and 100 | 150 and 150 |
| Pickup and amplifier, no attenuator | 20.3 to 36.3 | 175 and 175 | 16.1 to 24.2 | 100 and 100 | 200 and 200 |
| Coax cable from X1, 10 Ω | M = 2: 425 and 540 captures | 150 and 150 | 11.0 to 18.3 | 100 and 100 | 100 and 150 |
| Coax cable from X1, 51 Ω | 13.5 to 29.2 | 150 and 150 | 15.1 to 25.6 | 175 and 150 | 200 and 200 |

cpa.py records 70 µs at both clocks, and at 16 MHz the chip gets twice as far into the encryption in
that time, so each key byte has more moments to show itself. In every 16 MHz run of the table, three
to five key bytes leaked most between 34.2 µs and 40.3 µs after the trigger, when the cycle
simulator says that the chip does the last part of MixColumns. At 8 MHz that part comes after the
capture ends. The last column is the check: without that extra stretch the CPA needed 100 to 200
captures, about as many as the 150 to 175 at 8 MHz.

In the SPA the pickup with no amplifier did at least as well as the cable with the 10 Ω shunt. In
the CPA, with whole captures, the two needed the same medians. With `--low-pass` the cable too
needed only M = 1 at 8 MHz, at 24.4 to 35.7 sigma, where the pickup had 26.1 to 44.6. The amplifier
made neither attack faster. With the LED blinking we ran the pickup at 8 MHz only, in "The setups
side by side".

## A differential probe: NewAE's CW501

You do not need this part for the attacks. It answers one question: how does our pickup compare with
a probe made to read shunts like ours? NewAE's CW501 is such a probe [32], [36].

The CW501 is a differential probe: it has two tips and sends the oscilloscope the difference between
them, so it can sit on the shunt with no ground clip ("A differential probe, and the pickup"). Its
tips are two female pins that plug onto JP2's pins 1 and 2, the two ends of R1. From about 20 kHz up
it makes the voltage between them ten times bigger [32], [36].

We compared it at 3.3 V and 8 MHz, with the LED of "Noise on purpose: the LED" off and blinking:

- With our pickup, on our fourth board, the two did about equally well. spa.py found the password in
  271 captures, the fewest it takes, through either of them. For the key the CW501 needed 100 to 150
  captures, and the pickup with no amplifier 150 to 200 ("The setups side by side").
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
CW503. A flat cable with six wires joins them, in any of the CW503's 6-pin sockets, all wired the
same way [37]. The CW503 gives the CW501 +7.8 V and -7.8 V, and takes its own power from a micro-USB
cable or from the 5 V adapter that comes with it. Its three Power Good LEDs, for its +7.8 V, -7.8 V
and +3.3 V outputs, stay lit while those outputs are up [37]. The CW501's amplifier, an AD8129 [36],
[38], needs its supply at least 2 V above and below the voltage on the shunt [32], and +7.8 V and
-7.8 V leave plenty of room around our 3.3 V. Off the board, the CW501's red PWR LED and one of its
two green LEDs are lit; "Set the CW501's null" below puts the green one out. The silver part on its
SMA connector is an SMA saver: an adapter that stays on the connector, so that it wears out instead
of the CW501's own connector as cables go on and off.

**Power the CW503 before the board, and turn the board off before the CW503.** The AD8129 allows any
input from 0.3 V below its negative supply to 0.3 V above its positive one, and past those limits
its data sheet warns of permanent damage [38]. With the CW503 off, the CW501's supplies are not
powered and are near 0 V, and the 3.3 V on JP2 is far outside that.

To start:

1. Plug in the CW503 with its 5 V adapter. Do not feed it from the PC or hub that powers the board:
   when that goes off, the CW503 goes off too, while C6 and C7 still hold about 3 V. Wait for the
   CW503's Power Good LEDs and for the CW501's red PWR LED.
2. Plug the serial adapter into the PC: it powers the board.

To stop:

1. Unplug the serial adapter.
2. Wait until T.VCC reads under 0.3 V on the multimeter. On a kit built as NewAE ships it, C6 and C7
   still hold some voltage after the adapter is out.
3. Unplug the CW503.

Wait for that 0.3 V too before you plug the CW501 onto JP2. Take the CW501 off JP2 before you run
the board without the CW503.

Put no 50 Ω terminator on channel 1 with the CW501, the opposite of the pickup. The CW501 has a
49.9 Ω resistor between its amplifier and its SMA connector (R5 on its own schematic [36], a
different part from the board's R5). A terminator would take half of the voltage and that resistor
the other half, so the oscilloscope would get only half. With no terminator it gets the full ten
times, above about 20 kHz. The signal that bounces back up the coax from the oscilloscope's 1 MΩ
("The amplifier and the 50 Ω load") ends in the 49.9 Ω, which matches the coax.

Leave channel 1 at 1X: the CW501 makes the shunt's voltage ten times bigger, where a 10X probe makes
it ten times smaller. spa.py and cpa.py set 1X themselves.

When the coax is on, the metal of the SMA connector and of the SMA saver is the oscilloscope's
ground ("Every ground clip is the same wire"). Keep them off the board, as with the pickup's SMA
connector ("Wire it").

A jumper on JP2's pins 1 and 2 would join the two ends of R1 ("Build the board"). The CW501 does
not: its inputs draw only a few µA as long as the voltage across R1 stays under about 0.5 V [38].

The CW501 also has a hole marked GND, where a wire can join its ground to the board's [32]. Leave it
empty on this bench, as we did. The coax already joins the CW501's ground to the oscilloscope's, and
the trigger probe's ground clip joins the board's GND to the oscilloscope's too.

Anything you put on T.VCC acts like a small capacitor there, and takes a little of the fast changes
away from the shunt ("The board"). The CW501 is a smaller one than a 10X probe. By a rough
measurement of ours, it adds about 3 pF with its two female input pins. Siglent's data sheet gives
our 10X probe, a PP215, 13 pF to 17 pF, and an older edition 16 pF to 20 pF [21].

![The CW501 on JP2 of the second board, drawn](docs/img/setup_diff.png)

### <a id="set-it-up"></a>Set up the CW501

1. If the CW502 is on X1, or the rfsnitch PCB on JP2, take it off first, as "NewAE's CW502
   amplifier" or "The rfsnitch PCB" says. If your pickup has an amplifier, unplug its USB-C cable
   from the hub first. Then unplug the serial adapter and the CW503. Take every jumper off JP2, and
   any wire or hook off its pins 1 and 2. If your pickup is on the board, take the coax cable and
   the 50 Ω terminator off channel 1, and the amplifier off the pickup. If you soldered the pickup's
   two wires to R1, take the trigger probe off the board. With your safety glasses on, desolder the
   wires, then put the probe back. If your pickup took R1's place, as our plug-in one does, put a
   shunt there now. On our fourth board it was the 10 Ω one of "Plug-in shunts".
2. On a kit built as NewAE ships it, wait until T.VCC reads under 0.3 V ("The CW501 and its
   supply"). Then plug the CW501 onto JP2's pins 1 and 2, the row next to R1 (the photo of JP2's
   rows is in "Noise on purpose: the LED"). We put its + input on pin 2, on T.VCC's side. Swapping
   the two inputs only turns the trace over.
3. If the 10X probe is on channel 1, move its plug to channel 2 or take it off. Run a 50 Ω coax
   cable, SMA to BNC, from the CW501's SMA connector to channel 1, with no terminator, and the flat
   cable from the CW501 to the CW503.
4. Leave the trigger probe as in the lessons: its tip on T.TRIG, its ground clip on GND, its plug in
   EXT.
5. Plug in the CW503 with its 5 V adapter. Wait for its Power Good LEDs and for the CW501's red PWR
   LED, which gets its power through the flat cable. If the red one stays dark, unplug the CW503,
   push both ends of the flat cable in and start this step again. With the Power Good LEDs and the
   red one lit, plug in the serial adapter.
6. Set the null, as the next part says.

The 10X probe of the drawing, on T.VCC and channel 2, is there only to compare: the attacks through
the CW501 need only its coax on channel 1 and the trigger probe.

### <a id="set-its-null"></a>Set the CW501's null

Even a chip that only waits takes a steady current, so there is always a steady voltage across R1.
The CW501 makes that voltage bigger, which can push its output to the end of its range, where it
sticks [32]. The null takes the steady part away and leaves the changes. The zero button of a
kitchen scale does the same with the weight of the empty bowl. After the null, the output should be
at about 0 V, halfway between the CW501's +7.8 V and -7.8 V [32].

You set the null with a trimmer, a small adjustable resistor that you turn with a screwdriver. Two
green LEDs beside it show which way to turn it, and with both out the null is set [32]:

1. Set the null with everything as it will be when you measure, and with the board running its
   firmware: NewAE asks for the target with its power on and its clock running [32]. First look at
   channel 1: it takes no terminator. Ours still had one the first time, and taking it off lit a
   green LED again. The photos below are of that first null.
2. Turn the trimmer's screw until the lit green LED goes out. NewAE's page says to turn it toward
   the lit LED, and does not say whether that is clockwise [32]. The screw takes several turns [32],
   so nothing may change at first. If the lit one still does not go out, turn the other way. If the
   other green LED lights up, you went too far: turn back a little. Touch only the screw with the
   screwdriver.
3. Before each run, with the chip waiting for the PC, check that both green LEDs are out, and set
   the null again if one is lit. One that blinked faintly while the chip encrypted did no harm in
   our runs.

<p align="center">
  <img src="docs/img/diff_null_green.jpg" height="340" alt="The CW501 on JP2, a green LED lit, with numbers on its trimmer and its three LEDs">
  <img src="docs/img/diff_null_trim.jpg" height="340" alt="Turning the trimmer">
  <img src="docs/img/diff_null_done.jpg" height="340" alt="Both green LEDs out">
</p>

In the first photo, the trimmer (1) is the small pale block near the CW501's right edge. Its screw
is on the right side: the second photo shows a small screwdriver turning it. The lit green LED (2)
is right under the trimmer, and the other green LED (3) right above it. In the third photo both are
out. The red PWR LED (4) stays lit. The other lights of the first photo do not count: the board and
the oscilloscope have their own, and the green spots on the metal parts below are reflections of the
lit green LED.

The CW501 is on JP2 of our second board, behind JP8 and JP9, whose free pins and one label show in
front of it. Its SMA connector, with the SMA saver, points up, and its flat cable runs down to the
CW503.

The CW501's output does not have to be exactly 0 V: spa.py and cpa.py center the trace themselves.
After a null on our second board it averaged +0.03 V, with the chip waiting.

### Run the attacks through it

With the null set, leave the CW503 and the board on. spa.py needs the password firmware on the chip
("Load the firmware"), and cpa.py the AES firmware ("Load the AES firmware"). Both read the CW501 on
channel 1 and need no option but `--port`. Leave out `--probe` and `--coax`: they are for the 10X
probe and for the cable from X1. From the `rfsnitch` folder:

```
venv\Scripts\python spa.py --port COM5
venv\Scripts\python cpa.py --port COM5
```

If an `auto offset` line ends with a count such as `8 samples at the lowest code`, as cpa.py's first
one did on our bench, the trace touched the edge of the window. The program then moves the offset
and tries again by itself.

This is spa.py through the CW501 on our second board, with the LED off:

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

If it does not work through the CW501, check that:

- channel 1 has no terminator;
- the CW503's Power Good LEDs and the CW501's red PWR LED are lit;
- the CW501 is on JP2's pins 1 and 2;
- both green LEDs are out while the chip waits.

If the red LED is dark or the CW501 is on other pins, unplug the serial adapter at once, then the
CW503 when T.VCC reads under 0.3 V. Only then push the flat cable in or move the CW501, and go on
from step 5 of "Set up the CW501". "Setup problems we met" has more of what went wrong on our bench.

When you finish, stop as "The CW501 and its supply" says: the serial adapter goes out first and the
CW503 last.

### The LED's mountains through the CW501

On the second board, the CW501 went on JP2 as in the drawing above, and the 10X probe of "The
probes" on T.VCC, on channel 2, so that the oscilloscope showed both at once:

<p align="center">
  <img src="docs/img/diff_bench.jpg" height="300" alt="The bench with the LED off">
  <img src="docs/img/diff_bench_led_on.jpg" height="300" alt="The bench with the LED blinking">
</p>

The bench with the LED off, then blinking. The CW501 is on JP2, its coax goes to channel 1 and its
flat cable to the CW503, out of the picture. The 10X probe on T.VCC goes to channel 2, and the Bus
Pirate 6 that blinks the LED is on the left.

In the photos and on the two screens below, the upper trace is T.VCC and the lower one is the
CW501's output. On the screens T.VCC is purple, the CW501's output is yellow, and each square is
5 µs wide.

With the LED off, neither trace has mountains. T.VCC is an almost flat line near the top. The
CW501's output is a wide band, the chip's own fast work, with 40 ticks of the clock in each square:

![The LED off: no mountains on either channel](docs/img/diff_screen_led_off.png)

T.VCC's trace swells in two places, 40 µs apart, with a ripple at 2.8 MHz. The CW501 does not show
that ripple, so it is not current through R1. In other runs too, the 10X probe picked up bursts of
noise at that frequency, and we do not know where they come from ("The setups side by side").

With the LED blinking at 100 kHz, T.VCC shows the mountains, and the CW501's output has none: its
band steps up and down every 5 µs, with a thin spike every 10 µs, where T.VCC starts to climb.

![The LED blinking: the mountains on channel 2, steps on channel 1](docs/img/diff_screen_led_on.png)

The screens print their settings. The oscilloscope triggered on channel 2, as T.VCC fell through
3.06 V with the LED off and through 2.92 V with it blinking. The attacks trigger on EXT, as in the
lessons. We took both screens after another null, which left the CW501's output at -0.52 V on
average with the chip waiting. The f in the top right corner is the oscilloscope's frequency
counter, which reads the trigger channel [12]. It does not show the LED's 100 kHz here.

Smoothed over 1 µs, which takes the chip's 8 MHz clock out, T.VCC climbed and fell between 2.81 V
and 2.97 V, and the CW501's output stepped between -0.45 V and -0.33 V:

![The LED blinking: T.VCC's mountains, and the CW501's square wave](docs/img/diff_1_slope.png)

The steps come from the chip's own charge. The chip holds a little charge, like a small capacitor
between its VCC and GND pins. While T.VCC climbs, that charge has to grow, and the extra comes in
through R1, on top of the current the chip works on. While T.VCC falls, the chip lives partly on its
own charge, and less comes in through R1. The bottom row of the drawing in "A bigger shunt: more
signal, and more noise" shows both. So the current through R1 has two levels, one for the climb and
one for the fall, and it jumps between them each time the LED switches. That is close to a square
wave, a signal that jumps between two levels.

The CW501's + input is on pin 2, T.VCC's side, so more current through R1 takes its output down: the
output is at its lower level while T.VCC climbs.

The faster T.VCC moves, the bigger the step. The slope of T.VCC, how fast it climbs or falls, is the
dashed line in the figure above, turned over and scaled to the CW501's volts. The output follows it.
From the two we worked out how much charge the chip holds: as much as a capacitor of about 2.5 nF,
close to the 2.2 nF that we got on our fourth board by changing the shunt.

The extra current really flows through R1, so every probe across R1 sees it, our pickup too ("The
SPA through the pickup"). A differential probe takes out only the common mode, what moves both ends
of R1 together ("Across the shunt with two probes and Math").

### The attacks on the second board

We ran both attacks through the CW501 and through the 10X probe, on the bench of "The LED's
mountains through the CW501": our second board, the CW501 on channel 1 and the 10X probe on
channel 2. The commands for the CW501 are in "Run the attacks through it", with the firmware that
each program needs. For the 10X probe add `--probe --channel 2`, and `--low-pass`, as in the lessons
("The filter"):

```
venv\Scripts\python cpa.py --port COM5 --probe --channel 2 --low-pass
venv\Scripts\python spa.py --port COM5 --probe --channel 2 --low-pass
```

`--channel` names the channel that the programs read, and they turn the other channel off.

We made the runs one after the other, in 37 minutes, with the LED off and blinking. cpa.py ran with
`--traces 1000 --every 1000` through the CW501 and `--traces 2000 --every 2000` through the 10X
probe, so that it took all those captures and then attacked once. Each cell of the first table says
how many captures cpa.py needed for the whole key: the median over 20 random orders of those
captures, as in "How many captures", with the range over the orders in parentheses. One run of the
cpa.py command above stops as soon as the key checks out, so it gives one count, like one of the 20
orders. A new run brings new noise and can need more. Our CPA runs left `--low-pass` out: the rows
marked "afterwards" put the same captures through its filter.

| CPA on the second board, R1 51 Ω: median captures for the key | LED off | LED at 100 kHz |
|---|---|---|
| CW501 on JP2, channel 1 | 200 (150 to 500) | 250 (150 to 500) |
| CW501, `--low-pass` afterwards | 200 (150 to 300) | 250 (150 to 500) |
| 10X probe on T.VCC, channel 2 | 1,075 (850 to 1,400) | 1,375 (750 to 1,950) |
| 10X probe, `--low-pass` afterwards | 250 (150 to 500) | 450 (300 to 650) |

Do not read this table as "the CW501 is five times better". About an hour before, with the LED off
and without `--low-pass`, the same 10X probe on the same board had given the key with 300 captures,
and the password with 271 and 384 in two runs ("Less noise: a ground spring or a coax cable"). Its
captures had 2.0 mV rms in the FM band then, and 8.5 mV right after the runs of this table and the
next one. In between, we had taken the probe off the board and hooked it on again, now on channel 2.
We had also put the CW501 on JP2.

`--low-pass` takes most of that radio out, so its rows are the fairer comparison.

This is the SPA, one run for each cell:

| SPA on the second board, R1 51 Ω | LED off | LED at 100 kHz |
|---|---|---|
| CW501 on JP2 | M = 1: 271 captures in 40 s, 25.3 to 46.8 sigma | M = 1: 271 captures in 39 s, 18.7 to 24.5 sigma |
| 10X probe on T.VCC | M rose from 1 to 8: 2,123 captures in 304 s, about 5 minutes | M rose from 1 to 16: 4,907 captures in 700 s, about 12 minutes |
| 10X probe on T.VCC, `--low-pass` | M rose from 1 to 2: 384 captures in 57 s | M = 1: 271 captures in 40 s, 5.9 to 16.0 sigma |

271 captures at M = 1 is the fewest spa.py takes ("Run the SPA yourself"), so in those cells only
the sigmas tell the runs apart: the lowest and the highest that a right character reached, the first
sigma of its position line.

<details>
<summary>Does the CW501 disturb the 10X probe when both are on the board? We cannot say.</summary>

We took the CW501 off the board, its coax still on channel 1, left the probe as it was, and ran the
attacks through the probe again with the LED off:

| 10X probe on the second board, LED off | CW501 on JP2 | CW501 taken off |
|---|---|---|
| FM band, rms | 8.5 mV | 6.3 mV |
| SPA without `--low-pass`, captures | 2,123 | 805 |
| SPA with `--low-pass`, captures | 384 | 542 |
| CPA without `--low-pass`, median captures | 1,075 (850 to 1,400) | 550 (450 to 750) |
| CPA, `--low-pass` afterwards, median captures | 250 (150 to 500) | 300 (200 to 400) |

We made one run of each, and the runs without the CW501 all came last. So a slow change on the
bench, such as in the radio, would look like an effect of the CW501.

</details>

A long ground lead picks up radio, and how much it picks up changes with how it lies and from hour
to hour. The CW501 has no ground lead. On our fourth board, with the LED off, its captures had less
than 2 mV rms in the FM band ("Radio, and power-on").

### A tone on the supply, from 0.1 MHz to 30 MHz

A supply is never perfectly steady. How much of its movement reaches the CW501 and our pickup? To
find out, we moved the supply of our fourth board on purpose with a signal generator, an instrument
that makes a smooth wave of the frequency you choose. A wave of one frequency is called a tone. We
fed tones from 0.1 MHz to 30 MHz into the supply, between R5 and R1, one at a time.

![How much of a tone on the supply crosses the shunt](docs/img/diff_2_ripple.png)

Each point says how much of the tone at T.VCC shows across the shunt: 0.1 is a tenth of it. Each
labeled mark of the scale at the side is ten times the one below it: 0.01, 0.1, 1 and 10. Slow tones
hardly get through: less than a fiftieth at 0.1 MHz. Fast ones do: at 10 MHz about as much shows
across the shunt as at T.VCC. The CW501's line and our pickup's run close together, so our pickup
keeps a moving supply out about as well as the differential probe does. The hollow points at 3 MHz
and the gray part on the right are less sure.

The dashed line is what the chip's own charge should let through. The chip acts like a capacitor of
2.2 nF ("A bigger shunt: more signal, and more noise"). The current into a capacitor grows in step
with the frequency, and here it comes through the 10 Ω shunt:

```
tone across the shunt / tone at T.VCC = 2 × π × f × R × C
```

Here f is the frequency in hertz, R the shunt in ohms and C the capacitance in farads; 1 nF is a
billionth of a farad. At 1 MHz that gives 2 × 3.14 × 1,000,000 × 10 × 0.0000000022 = 0.14. At 2 MHz
it gives twice as much, 0.28. From 0.1 MHz to 2 MHz the CW501's points stayed between 0.88 and
1.17 times that line, and those of the pickup and its amplifier between 0.74 and 1.27. So what gets
through is close to the current that the chip's own charge takes as the supply moves, the same
current that makes the LED's square wave ("The LED's mountains through the CW501").

<details>
<summary>How we measured it, and how sure the figure is</summary>

The generator was a UNI-T UTG962E, set to 2 V peak to peak. The tone went in at C3's receptacle, the
LED's place, with the LED taken out, through two 51 Ω resistors in series with a 100 nF C0G
capacitor. The capacitor keeps the board's 3.3 V out of the generator, and the resistors limit the
current the generator pushes in. The generator's ground lead went on the GND test point next to the
RST button: like a probe's ground clip, it goes on GND only. With the CW501 on JP2, turn the
generator's output on only while the CW503 is on: the tone reaches JP2 too.

We measured the tone at T.VCC with the 10X probe on channel 2, its tip on JP2's pin 2, and the tone
across the shunt on channel 1, with no bandwidth limit. A sweep is all the tones in turn, and we
made one with each of these on channel 1: the CW501, the pickup and its amplifier, the pickup with
no amplifier, and the pickup with NewAE's CW502 ("NewAE's CW502 amplifier"). The figure divides each
curve by a fixed gain, 10 for the CW501 and 32 for the pickup and its amplifier ("The amplifier and
the 50 Ω load").

The pickup's shunt gets less of the current that the chip's charge takes: with 50 Ω on its output,
the pickup takes a sixth ("Impedance: the pickup on the shunt"). The 32 that divides its curve is
the amplifier's gain over the pickup straight into 50 Ω, so the pickup's points should be at about
0.83 times the CW501's. From 0.5 MHz to 2 MHz, tone by tone, they were 0.84 to 0.87 times the
CW501's, but 1.08 times at 0.1 MHz and 0.94 times at 0.2 MHz.

From 5 MHz to 10 MHz both were below the line, the CW501's points at 0.71 to 0.78 times it and the
pickup's at 0.69 to 0.70: tone by tone, the pickup's were 0.90 to 0.96 times the CW501's. There the
tone at T.VCC itself was 1.3 to 1.5 times as strong in the pickup's sweep as in the CW501's. We
think the pickup's red wire did that ("Our pickup"). A wire acts a little like a coil ("The coil"),
and the chip like a capacitor. In series, the two make a tone near one frequency come out bigger on
the capacitor, here at T.VCC. By our calculation 10 cm of wire, with the chip's 2.2 nF, would give
those 1.3 to 1.5 times. We have not tried a shorter wire. If we divide each sweep by its gain alone
and leave T.VCC's tone out, the pickup's tone across the shunt is 1.14 to 1.36 times the CW501's
from 5 MHz to 10 MHz.

On an earlier day, the same two sweeps on our third board had put the pickup's points at 1.1 to
1.3 times the CW501's from 0.5 MHz to 2 MHz, and at 2.2 to 3.5 times from 5 MHz to 10 MHz. We think
the probe on T.VCC read low in that day's pickup sweep, its hook holding the metal badly ("The
probes"): with T.VCC's tone left out, the pickup's tone across the shunt was 0.72 to 0.86 times the
CW501's from 0.5 MHz to 2 MHz, and 0.82 to 0.88 times on the fourth board. From 5 MHz to 10 MHz it
was 1.65 to 2.36 times that day and 1.14 to 1.36 times on the fourth board, and we have not found
why.

A gain that changes with the frequency would move its curve up or down. The sweep through the pickup
with no amplifier put the amplifier's own gain at 31 to 36 times from 0.1 MHz to 10 MHz, which moves
its curve there by about a tenth at most. NewAE's typical response of the CW501, its gain at each
frequency, is not flat either: at 30 MHz, the end of the figure, it is about 2 dB (1.3 times) higher
than at 2 MHz, and at 90 MHz about 6 dB (2 times) higher [36]. Below 2 MHz that response falls, to
about 5 dB lower at 0.1 MHz (a little over half), but the CW501's points in the figure show no such
fall.

Above 15 MHz the 10X probe that read T.VCC gives less than the coax cable does, 0.86 and 0.90 of it
at 16 MHz ("The 10X probe at 16 MHz"), so the right end of the figure is less sure. At 3 MHz the
tone at T.VCC came out weakest, under 1 mV, so the two 3 MHz points are less sure too, and drawn
hollow.

</details>

### Radio, and power-on

How much FM radio gets into the CW501 and into our pickup? We measured the FM band, from 80 MHz to
110 MHz, on our fourth board with the LED off. The CW501's output had 1.9 mV and 1.8 mV rms in it,
in two sets of 64 captures. Most of that was the oscilloscope's own noise at 0.2 V a division.
Through the pickup, at its amplifier's output, it was 9.5 mV and 11.3 mV. We did not measure either
gain at those frequencies, so we cannot say which of the two picks up less at the shunt.

Put no amplifier after the CW501: its output is already ten times the voltage across the shunt, and
the attacks did not need one.

<details>
<summary>What such an amplifier would get at power-on</summary>

We looked at it on our third board, with a 50 Ω terminator in its place for this test only. In three
power-ons each, the CW501's output moved up to 88 mV from its level in short spikes, and the
pickup's, with no amplifier, 33 mV at most. These records start with T.VCC already at 0.5 V to
0.8 V, so they hold a smaller rise than the one that gave the 72 mV of "What the transformer keeps
away from the amplifier".

</details>

## NewAE's CW502 amplifier

You can leave this part out: neither the lessons nor the pickup needs it, and after the pickup it
made no attack faster ("The setups side by side").

NewAE's CW502 is a small amplifier board, an LNA (low noise amplifier) with two SMA connectors, one
in and one out. It goes between a probe and an oscilloscope, and NewAE's page says that it can also
amplify the signal of a shunt [39]. It takes 3.0 V to 3.6 V, from a lab supply or from NewAE's own
supply, the CW503 ("The CW501 and its supply") [39]. The amplifier on it is NXP's BGA2801, with
about 20 dB of gain, ten times in voltage. A 100 nF capacitor in series with its input, and another
with its output, keep steady voltages out [39].

We measured its gain on our fourth board, after our pickup and into the 50 Ω terminator, with tones,
waves of one frequency, fed into the supply one at a time ("A tone on the supply, from 0.1 MHz to
30 MHz"). It was 6.7 times (16.6 dB) at 0.1 MHz, and 7.3 to 7.8 times (17.3 dB to 17.9 dB) from
5 MHz to 10 MHz, where the 32 dB module gave 31 to 32 times. NewAE's own plot starts at 7.4 times
(17.4 dB) at 0.1 MHz and reaches 11.5 times (21.2 dB) at 40 MHz [39].

Two limits of the BGA2801 matter here [40]:

- Its input takes at most about 1 V peak, 1 V up and 1 V down from the middle, for a tone into 50 Ω.
  The data sheet gives it as a power, +10 dBm, which is 10 mW.
- Its gain falls by 1 dB, about a tenth, when the input reaches about 63 mV peak to peak (-20 dBm).
  The data sheet gives this for 250 MHz and above.

Our pickup with no amplifier already gives that much: 63 mV to 73 mV peak to peak into the 50 Ω
terminator, by the first `auto offset` lines of its runs in "The setups side by side". Those lines
ended in `3.0 times the others` to `3.4 times the others`: the trace went that many times as far up
as down, measured from its median ("Run the SPA yourself"). Through the CW502 it was only 1.9 to 2.1
times, with the top at about +0.20 V, so we think that the CW502 flattened the tops of the highest
peaks, as the 32 dB module did ("The amplifier and the 50 Ω load"). On the chip's signal, from its
lowest to its highest point, both amplifiers also gave less in those runs than on the tones. With
the LED off, the CW502 gave 5.2 to 5.3 times the signal of the pickup with no amplifier, and the
module 21 to 22 times. The attacks through the pickup and the CW502 still found the password and the
key.

With the CW502 after the pickup, no steady voltage reaches it, and at power-on the transformer let
through at most 72 mV into 50 Ω on our third board ("What the transformer keeps away from the
amplifier"). To put it there, in place of the 32 dB module:

1. If the CW502 is on X1, take it off first, as the text after this list says. Unplug the 32 dB
   module's USB-C cable if it is on, then the serial adapter, then the other USB cables except the
   CW503's. If the CW501 is on JP2, wait until T.VCC reads under 0.3 V on the multimeter. Then
   unplug the CW503.
2. If the CW501 is on JP2, take it off: it needs the CW503 on before the board ("The CW501 and its
   supply"). Then put the pickup back on the board ("Build the pickup", or "Our pickup" for one that
   plugs in), and the trigger probe if you took it off to solder.
3. If the 32 dB module is on the pickup, take the coax cable off the module, then the module off the
   pickup. With no module, take the cable off the transformer's SMA connector.
4. Screw the CW502's input onto the transformer's SMA connector, through an SMA male to male adapter
   if both are female ("What the pickup needs").
5. Take its output to channel 1 with the coax cable, through the 50 Ω terminator.
6. Join the CW502 to one of the CW503's 6-pin sockets with a six-wire flat cable.
7. Check for a short circuit as "Wire it" says.
8. Plug in the CW503, then the USB cables of the oscilloscope and the serial adapter.

Give spa.py and cpa.py `--volts-per-div 0.05`, as we did in "The setups side by side". Before you
take a cable off, unplug the USB cables and the CW503 again.

We also ran the CW502 on X1, one of the board's own SMA connectors ("The setups side by side").
There it needs more care. Never turn the board on or off while the CW502 is on X1: to stop, unplug
the CW503, take the CW502 off X1, and only then turn the board off. Keep the 32 dB module off X1:
its seller gives no limit for its input.

Put the CW502 on X1 only on a board like our fourth: one with a 100 nF capacitor under JP2 ("Our
boards, by number") and no jumper on JP2's pins 2 and 4. The kit does not have that capacitor. With
the jumper on, X1 stays at T.VCC's 3.1 V, and the CW502's input would jump to that voltage when you
screw it on.

<details>
<summary>The CW502 on X1, step by step, only for a board with a 100 nF capacitor under JP2</summary>

That capacitor passes every jump of T.VCC on to X1, and two of them come close to the CW502's limit,
about 1 V, or go past it:

- Power-on. On our third board it put up to 820 mV into 50 Ω through a 100 nF capacitor with no
  transformer ("What the transformer keeps away from the amplifier").
- The moment you screw the CW502 on. With nothing on X1 the capacitor does not charge, so X1 is at
  up to about 3.1 V, like T.VCC, and the CW502's input would take that jump. This is our
  calculation, not a measurement, and so is step 1: we have not tried the resistor.

If the CW501 is on JP2, take it off first, as "The CW501 and its supply" says: in step 2 the board
runs with the CW503 unplugged, and that may damage the CW501 for good. With the USB cables and the
CW503 unplugged, take any amplifier and the coax cable off your pickup. Then plug the oscilloscope
and the serial adapter back in. The CW502 must not be on X1 at power-on, so take these steps with
the board running:

1. Hold a 10 kΩ resistor across JP2's pins 4 and 6, X1's side of the capacitor and GND, for 5 s,
   then take it off. The capacitor charges through it within a few milliseconds, and X1 comes down
   to 0 V. By our calculation the resistor lowers T.VCC by only about 0.02 V meanwhile. A 50 Ω load
   would pull T.VCC under 2.5 V for several microseconds.
2. With the CW503 unplugged, screw the CW502's input onto X1, through an SMA male to male adapter if
   both are female. Take its output to channel 1 with the coax cable, through the 50 Ω terminator.
   Join the CW502 to the CW503 with the six-wire flat cable.
3. Plug in the CW503. Then spa.py and cpa.py need no option but `--port` ("The setups side by
   side").

</details>

## <a id="to-do-real-targets"></a>Real targets

This part is work in progress, and no lesson needs it. We will add boards here one at a time, with
what we changed and what came out. So far there is one, an Arduino UNO clone.

Cheap boards from the internet make good targets to practice on. Nobody built them to be measured,
so each needs a few changes first, and the soldering is much finer work than the kit's. We load our
own firmware, the password and AES builds of the lessons, into the board's chip, so the trigger
pulse is there too. A product as it is sold is harder: it runs a program that you do not know, no
pin tells the oscilloscope when to record, and it may allow only a few tries ("What made this easy,
and what a real device changes"). Practice only on boards of your own, or with the owner's
permission, and only on boards at 3.3 V or 5 V that a PC powers by USB: never on anything that plugs
into a wall socket.

### The usual changes

The drawing shows a board's supply before and after the changes. Its numbers are those of the first
five steps:

![A board's supply before and after the changes: the shunt across the gap, the pickup across the shunt](docs/img/setup_real_target.png)

Before you start, unplug the board, take every probe off it ("Good habits") and put your safety
glasses on.

1. Find the chip's VCC pins in its data sheet, and break the path from the board's supply to them.
   Cut the track that feeds them, a copper line on the board, or lift the pins: melt the solder of
   each one and raise it off the board.
2. Put the shunt across that gap, between the board's supply and the VCC pins. They must get their
   supply only through it.
3. Put the pickup across the shunt, as on the Notduino ("Build the pickup"). With the lessons' 10X
   probe in its place, skip this step: its hook goes on the shunt's end at the chip, after the
   checks of "Probes on a board you did not build".
4. Take off any capacitor between the shunt and the chip: it would supply the fast changes in the
   chip's current, and those would not go through the shunt ("The board").
5. Find a place for the trigger probe. Our firmware pulses PC0, A0 on an Arduino ("The trigger"). If
   no header or test point is joined to that pin, solder a short wire to it, as "Probes on a board
   you did not build" says.
6. With the board still unplugged, check with the multimeter on ohms that neither end of the shunt
   reads close to 0 Ω to GND after a few seconds. Then plug the board in. A 10 Ω shunt takes 10 mV
   for each mA that the chip draws, so read the chip's VCC, on DC volts, at the chip's end of the
   shunt, never on the chip's pins. It must still be high enough ("The shunt's size"), and the shunt
   must take under 0.3 V ("What changes").
7. If the chip resets or gives wrong answers, unplug the board, take every probe off it and solder a
   C0G capacitor from its VCC pins to GND, the smallest that solves it: start at 100 pF, and go up
   only as far as you must. The chip already holds about 1.5 nF to 1.8 nF of its own, and every
   picofarad you add takes a little more of the fast changes away from the shunt ("A bigger shunt:
   more signal, and more noise").

### What to have at hand

- A kit of C0G capacitors, from a few pF to a few nF.
- Thin film resistors for shunts, in several values such as 10 Ω, 22 Ω and 51 Ω ("Parts that are
  not ideal" says what thin film is, and why).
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
- A microscope or a strong magnifier: the chip below comes in a TQFP-32, a small square package (the
  case of a chip) with its 32 pins 0.8 mm apart [9].
- A multimeter with a capacitance range, to check the capacitors you add.
- Alligator clips for the multimeter's leads, so that a lead holds a point on its own.
- For the UNO clone below, also hot glue or double-sided foam tape, and two short pieces of solid
  wire if its header has sockets. Of the shunts it needs only the 10 Ω one, and no copper tape.

### Parts that are not ideal

For the lessons and the pickup no part needs upgrading: both attacks worked with the parts we had.
Some capacitors on our boards are not C0G, and not all our resistors are thin film. We have not
measured what that changes on our bench.

<details>
<summary>What to know when you choose parts for another board: ceramic capacitors and thin film</summary>

- Ceramic capacitors come in classes. Those of class 2, such as X7R, are made of barium titanate
  [41], [42]. Their value changes with the DC voltage across them and with temperature, while C0G,
  of class 1, barely changes [42]. They are also piezoelectric: a voltage makes them move, and a
  knock or a vibration makes a voltage across them [41], as in a microphone. Murata gives class 2
  for decoupling, which is keeping the supply steady, the job of C1 to C5. It gives class 1 for
  tuning and matching, jobs where the value must not change [42]. The 100 nF in series with the
  transformer's primary passes the signal, a job Murata calls coupling and lists for both classes
  [42]. We used C0G there, as "What the pickup needs" asks, and have not tried a class 2 one.
- A thin film resistor is a very thin layer of metal on ceramic, and a thick film one is a paste
  printed on ceramic and baked [43]. Thin film resistors add less noise of their own than thick film
  ones: "Thin film exhibits lower noise, beneficial for low-level analog signals" [43].

</details>

### Probes on a board you did not build

A board you did not build may have no GND point marked near its chip, and nothing on it tells you
whether its GND is joined to the oscilloscope's ground. If the two are at different voltages, the
first ground clip makes a short circuit. Take these steps only if all of this is true:

- The board runs at 3.3 V or 5 V, like ours.
- It takes its power from a USB port of a PC, straight or through a USB hub.
- The oscilloscope's USB cable goes to that same PC, and stays there while a probe is on the board.
  Plug it in even if you use the oscilloscope over the LAN: that PC joins the board's GND to the
  oscilloscope's ground.

Leave a board that runs from a battery or from its own power adapter for later. Never probe a board
fed from the mains, such as one inside anything that plugs into a wall socket ("Good habits"). On
the UNO clone below, the header's GND and A0 are the points, so only the measurement is left, after
the clone's own checks.

With the board's USB cable unplugged:

- Find a GND point near the chip, not on the chip's pins. First find the chip's GND pins in its data
  sheet: on the UNO clone's TQFP-32 they are pins 3, 5 and 21, counted as "An Arduino UNO clone with
  the ATmega328P in TQFP-32" shows [9]. Set the multimeter to its ohms range and hold one lead on
  one of those pins. With the other lead, touch a test point, a pad or a header pin. If it reads
  under 1 Ω, and still does after a few seconds, that point is GND. If the ground clip cannot hold
  it, solder a short wire to it. Every clip you put on it must touch nothing else, no pin of the
  chip and no other pad [13].
- Give the probe something to hook at each pin you will measure. Never hold a probe's tip, or a
  multimeter's, on a chip's pin while the board runs. The TQFP-32's pins are 0.8 mm apart [9], and a
  tip that slips touches two of them. That is a short circuit: it can damage the board, and its
  spark can damage the tip [14]. Take a short piece of the enameled wire, with its coat off at both
  ends. Solder one end to the pin. Bend the other end into a small loop for the hook, away from
  every other pin and pad. Then tape the wire down next to the chip, so that the probe does not pull
  on the pin. You can also solder the wire to a test point or a pad that reads under 1 Ω to the pin.
- Look at each joint under the magnifier: no solder may join it to the next pin, and if it does,
  take the solder off with desoldering braid and the iron. Then check with the ohms range that each
  wire reads under 1 Ω to its pin, and not close to 0 Ω to GND.

![A probe tip slipping between two pins, and a wire soldered to the pin](docs/img/habit_slip.png)

Then measure, before any probe goes on. The numbers in the drawing below are those of the steps:

1. Clip the multimeter's black lead, in the socket marked COM, to your GND point. Put its red lead
   in the socket marked V, not in the one for amperes (A), and its dial on volts, on a range of 20 V
   or more if it has ranges. With the oscilloscope's USB cable in the PC, plug the board's USB cable
   into the same PC, with no probe on the board and every probe kept away from it.
2. Touch the red lead to the metal ring of a free input of the oscilloscope. If no input is free,
   touch the metal plug of a probe that is in one. Read DC volts, then AC volts. Both should be
   close to 0 V, about what the meter shows when its two leads touch each other.
3. If either reads more, stop. Unplug the board's USB cable from the PC before you touch the board,
   and put no probe on it until you know why. A reading with a minus sign counts too: with the black
   lead on a supply point, the meter shows about -3.3 V or -5 V. Your point may not be GND, or
   something may keep the board's GND apart from the oscilloscope's ground. A ground clip there
   would join two points at different voltages ("The oscilloscope's ground"). Check the point, and
   where each USB cable goes.

![Where the multimeter goes before the first probe](docs/img/habit_measure.png)

When both read close to 0 V, unplug the board's USB cable and put the probes on as "Good habits"
says: each ground clip on your GND point first, then each tip.

### An Arduino UNO clone with the ATmega328P in TQFP-32

An Arduino UNO is a ready-made board for learning to program a microcontroller, and a clone is
another maker's copy of it. Many clones have the ATmega328P in a TQFP-32, a small square package
with 32 pins, where the Notduino has the long one with 28. They run it at 5 V and 16 MHz: first read
the two rules for 5 V in "What changes". The changes listed there are for the Notduino.

This is much finer work than the kit: you lift two pins of a row whose pins are 0.8 mm apart [9].
Use a board that you can afford to lose. We have not run this repository's spa.py and cpa.py on our
UNO clone. The closest case where we ran them is our fourth board at 16 MHz and 5 V.

If your UNO has the long 28-pin chip in a socket, as the Notduino does, you do not have to lift such
fine pins: that chip has one VCC pin, pin 7, which can stay outside the socket and take the shunt
there. We have not tried that yet, so the steps below are only for the TQFP-32.

Our clone came from AliExpress, with a CH340 as its USB-serial chip. If the PC shows no port for it
("What to install" says where to look), install the driver from the site of that chip's maker, WCH
(https://www.wch-ic.com/), and from no other site.

Read the chip's marking first: it must say MEGA328P, with or without AT before it (the data sheet
lists the ATmega328P-AU and the ATmega328P-AN in TQFP-32 [9]). With another chip, such as an
ATmega328PB, marked MEGA328PB, or an LGT8F328P, stop: its pins may do other things, and nothing here
covers them.

Load the firmware before you change anything, so that a fault found after the change points to the
change. Plug the UNO into the PC and load `password_16mhz.hex` over its USB, at 115200, with the
command that "Load the firmware" gives for an UNO. Check that the chip answers, as "Check the chip"
says. The UNO has a capacitor in its DTR line, so leave `--dtr 0` out of that command. Then unplug
the UNO.

<details>
<summary>Only if avrdude gives up after its 10 attempts: write the bootloader back with the USBasp.</summary>

First check the port and the 115200 in the command. If both are right, the chip may have lost its
bootloader, as ours had. Only then, write optiboot back with the USBasp, as we did, on the UNO's ISP
header, marked ICSP:

1. Unplug the UNO and the USBasp from the PC, and choose what feeds the board. If the USBasp has a
   Power target jumper, open it: the UNO's USB then feeds the board, as on ours. If it has a jumper
   for 3.3 V and 5 V in its place, set that one to 5 V: the USBasp then feeds the board, so leave
   the UNO's USB unplugged until the USBasp is off the board.
2. Find which way the plug goes. The ICSP header has plain pins, so the plug fits either way round
   ("Build the board"). With the multimeter on ohms, find the row of three pins that read under 1 Ω
   to the UNO's pins 12, 13 and RESET: in the drawing below they are 1, 3 and 5. The plug's key, or
   the mark of its pin 1, goes on that side. Turned round, the plug puts the UNO's 5 V on the
   USBasp's RST, a pin that the USBasp holds at 0 V while it programs.
3. Put the plug on, and leave the jumper as step 1 says: "A new chip" closes it only for the
   Notduino. Plug the UNO into the PC, unless the USBasp feeds it. Then plug the USBasp in, and run
   the command of "A new chip" that writes the fuses and optiboot.
4. Unplug both and take the USBasp off the UNO. Then plug the UNO back in, load the firmware over
   its USB, check that the chip answers and unplug the UNO, as above.

![The six pins of the UNO's ICSP header, and the side for the plug's key](docs/img/setup_icsp_uno.png)

On Arduino's own UNO R3 the header stands this way when the USB port is on the left. On a clone it
may be turned, so measure before you put the plug on. If the board has a second header like this one
next to the USB port, that one is for its USB chip.

</details>

The pins that matter, from the data sheet's 32-pin TQFP seen from the top, pin 1 at the dot and the
others counted counterclockwise [9]:

| Pin | What it is | What to do with it |
|---|---|---|
| 4 and 6 | VCC | Lift both off the board |
| 3, 5 and 21 | GND | Leave them |
| 18 | AVCC | Leave it on the board's 5 V |
| 23 | PC0, A0 on the board | The trigger |
| 30 and 31 | PD0 (RX) and PD1 (TX) | Leave them: the USB-serial chip talks through them |

In the drawing below, the count is on the left and the change on the right: pins 4 and 6 are off
their pads and joined by a wire, so all the current into the VCC pins goes through the shunt. To
count, turn the UNO until the chip's dot, a small round mark in one corner, is at the top left.

![A square chip with its pins counted, and pins 4 and 6 lifted and joined by a wire](docs/img/setup_tqfp.png)

Both VCC pins must come off: they feed the same chip, so one left on the board's 5 V would feed it
around the shunt. Put your safety glasses on and unplug the UNO before you start, and keep it
unplugged until the checks below pass. With its VCC pins lifted, the chip gets no supply at VCC, but
AVCC and the RX pin would still get 5 V. That breaks the data sheet's rule: no pin except RESET may
go above VCC plus 0.5 V [9].

1. Check the count: with the multimeter on ohms, pins 4 and 6 read under 1 Ω to the 5 V pin of the
   board's header, and pins 3 and 5 under 1 Ω to a GND pin. Counted in the wrong direction, the
   fourth and sixth pins would be 30 and 28.
2. Lift pins 4 and 6 off their pads, one at a time. Heat the joint with a fine tip, slide a needle
   or a blade under the pin, and raise the pin a little, only until it no longer touches its pad.
3. Cover the two pads with polyimide tape, so that the lifted pins cannot touch them again.
4. Join pins 4 and 6 with a piece of enameled wire, its coat off only where you solder it, arched
   over pin 5 without touching it: pin 5 is GND, and a short there would put the whole 5 V across
   the shunt. Let the wire go on from pin 6 to a place away from the chip, as in the drawing.
5. Solder a 10 Ω shunt from the end of that wire to the board's 5 V, at a point away from the chip
   too, such as the 5 V pin of the header, so that solder cannot reach the lifted pins or the GND
   pin beside them. If the header has sockets in place of pins, solder on the back of the board,
   where their legs come through, and check that no solder joins the 5 V leg to the legs next to it.
6. With only the 10X probe of the lessons, skip this step: the end of this section says where its
   tip goes. With a pickup, solder it across the shunt, its capacitor's wire at the 5 V end ("Build
   the pickup"). If your pickup has its own 10 Ω shunt, as our plug-in one does ("Our pickup"),
   leave out the shunt of step 5: the pickup's lead at the capacitor's end goes to the 5 V, and its
   other lead to the end of the wire.
7. Stick the shunt and the pickup to the UNO with hot glue or double-sided foam tape (ours are on a
   small board of their own). The pickup's legs and its SMA connector must touch no metal of the UNO
   ("Wire it"). Let the coax cable rest on the table, and the amplifier too if you use it, so that
   nothing pulls on the lifted pins.
8. Leave AVCC, pin 18, on the 5 V, and the board's capacitors where they are: they are on the
   supply's side of the shunt now.

The shunt can be 10 Ω here, though "What changes" asks for 4.7 Ω on the Notduino. There, on our
fourth board, R5 and the contacts already took 0.44 V of the 0.5 V that the rule above allows. The
UNO has no such resistor: in step 1, pins 4 and 6 read under 1 Ω to the 5 V pin. We have not tried
22 Ω on the UNO. The kit's 51 Ω would break another rule, that AVCC stays within 0.3 V of VCC [9]:
on our fourth board, at 16 MHz and 5 V, it took 371.4 mV ("Check the supply and the clock").

With the UNO still unplugged, check with the multimeter on ohms:

| One lead on | The other lead on | It must read |
|---|---|---|
| The end of the wire where the shunt starts | The 5 V pin | The shunt's value, and nothing lower |
| The same end, then the 5 V pin | GND | Not close to 0 Ω after a few seconds, once the meter has filled the board's capacitors. If either still is, solder joins two pins, or the wire touches pin 5 |
| The same end | Pin 4, then pin 6: the metal of the pin, between its joint and the chip | Under 1 Ω. A joint can look good and make no contact if the wire kept its coat |
| Pin 18, AVCC | The 5 V pin | Under 1 Ω |
| The shell of the transformer's SMA connector | Each end of the shunt | Not close to 0 Ω. The shell becomes the oscilloscope's ground, so close to 0 Ω is a short circuit ("Where the secondary gets its ground") |

Look at pins 3 to 7 under the magnifier too: no solder may join two of them.

When all of that is right, go on in this order:

1. With no probe and no coax cable on the board, plug the UNO into the PC. The firmware is on the
   chip already.
2. Keep the multimeter's tips off the header's 5 V pin: the pin next to it is GND, and a tip on both
   makes a short circuit. With the meter on DC volts and its black lead on the GND beside pin 13,
   read the end of the wire where the shunt starts, away from the chip. It must read 3.8 V or more
   ("Check the supply and the clock").
3. Put one lead on each leg of the shunt, close to its body: it must read under 0.3 V. With 10 Ω,
   expect tens of millivolts. On our fourth board, at 16 MHz and 5 V, it read 81.9 mV, so the chip
   took 8.2 mA, with 4.68 V on its VCC. Less than 1 mV means that the wire makes no contact, or that
   the chip does not run.
4. Unplug the UNO. If a reading is off, find out why before you go on.
5. If the header has sockets, push a short piece of solid wire (a single strand, bare at both ends)
   into A0 and another into a GND socket, for the hook and the clips to hold.
6. Measure as "Probes on a board you did not build" says, then unplug the UNO again.
7. With the trigger probe in EXT and its switch at 1X, as in the lessons, put its ground clip on
   GND, then its tip on A0, which is PC0.
8. Join the pickup to channel 1 with its coax cable, through the 50 Ω terminator. This is the setup
   with no amplifier.
9. Plug the UNO back in and run the commands of "The pickup with no amplifier", with the UNO's port
   in place of COM5. Before cpa.py, load `aes_16mhz.hex` at 115200 ("Load the AES firmware"). "The
   pickup at 16 MHz and 5 V" says how we ran the amplifier at 16 MHz.

With the 10X probe of the lessons in place of the pickup, leave out the pickup and the terminator.
In step 8, plug the probe into channel 1, put its ground clip on GND, then its tip on the end of the
shunt that joins the wire. In step 9, run the lessons' commands, with `--probe --low-pass`. On our
fourth board at 16 MHz and 5 V, with a 10 Ω shunt, spa.py took 961 and 1,197 captures that way ("The
10X probe at 16 MHz"). We have not tried it on the UNO.

## Questions that everybody asks

- Can I use a logic analyzer in place of the oscilloscope? Not a plain one. It only tells high from
  low, and the chip's work moves T.VCC by about 0.1 V out of 3 V. Some models have analog inputs
  too, which measure a voltage, and we have not tried them.
- Can I use a sound card? Not here. At 48,000 samples a second it takes one sample every 21 µs, and
  the whole check of our password lasts about 10 µs.
- Can I attack another chip? The ideas are the same. You need a trigger and a shunt in its supply
  ("The usual changes"), and a program that talks to it. We have tried only the ATmega328P.
- What if the password has capital letters or symbols? spa.py tries only `a` to `z` and `0` to `9`,
  the list `ALPHABET` in [rfsnitch/spa.py](rfsnitch/spa.py). At any other character it finds no
  winner. It then doubles M, the captures that it averages for each attempt, up to 256, and stops
  with an error, after 45 minutes or more at the speed of our runs.
- Why is the shunt in the VCC wire? NewAE's board has R1, the shunt, there. A shunt in the GND wire
  sees the current come back, and others use it [44].
- Can I build the circuit on a breadboard, which joins parts with no solder, or wind my own
  transformer? We have tried neither. The SPA lab of "The Hardware Hacking Handbook" has an
  ATmega328P on a breadboard, with a shunt in its VCC, and finds its password [14]. Others wound a
  coil of 7 turns around a capacitor [45].
- Why not read the password or the key with the programmer, the USBasp? On our chip you can: its
  lock byte ("A new chip") leaves the program, with the secret in it, open to read [9]. A product
  should lock the program, and then the current is a way in that is still open.

## Where to go from here

To try on paper, on your bench or on our captures ("No bench yet? Attack our captures"):

- How many captures does spa.py need at least for a password of 10 characters? "What spa.py prints"
  has the sum for 7. (Answer: 10 × 37 + 9 × 2 = 388.)
- Ask a friend to build the password firmware with a password that you do not know, and to give you
  only the .hex file ("Load the firmware"). Find the password. Do the same with a key ("Load the AES
  firmware").
- In "Run the attack", the key that came out with 200 traces has one wrong byte. Suppose that you
  know this, but not which byte it is. How many keys would you have to try at most? (Answer:
  16 bytes × 255 other values = 4,080.)
- Run cpa.py on our captures with `--traces 200`. Which byte of the key does its table tell you to
  doubt first? (Answer: byte 9. Its `peak |r|`, 0.346, is the closest to its `best wrong`, 0.342,
  and it is the wrong one. So 255 tries are enough in place of 4,080.)
- Keep a copy of the folder `firmware/password/`, since a build writes over its two .hex files. Then
  put the check of "How to stop these attacks" into `firmware/password/password.c`, in place of
  `password_ok`, build it, load it and run spa.py. We have not tried it. If M keeps doubling, no
  character stands out: stop spa.py with Ctrl+C.

To read, the easiest first:

1. NewAE's SCA101 course (SCA is side-channel analysis), with labs on the same two attacks [2], [3].
   It also runs on power traces recorded beforehand, with no hardware.
2. "The Hardware Hacking Handbook" [14]: chapter 2 for the oscilloscope, chapters 8 to 12 for power
   analysis. It also covers glitching, which disturbs a chip for an instant so that it makes a
   mistake.
3. "Introduction to differential power analysis" [10]. A copy is in [stuff/](stuff/).
4. S. Mangard, E. Oswald, T. Popp, "Power Analysis Attacks: Revealing the Secrets of Smart Cards",
   Springer, 2007: chapter 5 for SPA, chapter 3 for the power models, chapter 4 for the
   signal-to-noise ratio (SNR) and chapter 6 for CPA. https://doi.org/10.1007/978-0-387-38162-6

You will also meet electromagnetic analysis: a small coil held over the chip reads its magnetic
field in place of its current, and the rest of the attack is the same [10].

## Prior work, and what rfsnitch adds

You need none of this part to do the lessons: it says who measured chips this way before us, and
what is new here.

A transformer on a chip's supply is not our idea. In his PhD thesis, published in 2005, Sergei
Skorobogatov of the University of Cambridge put a transformer in a microcontroller's power or ground
line in place of a resistor. Its core was ferrite, a magnetic ceramic. He called it a new approach.
With it, an oscilloscope's standard passive probe gave almost the same result as an active one, a
probe with an amplifier inside [46]. To measure a device's power, Kocher and his colleagues suggest
a resistor in series with its power line, or a current probe there, which the next part explains
[10]. The works below are the closest to ours that we know of, each as its own source describes it.
Tell us in an issue what is missing (https://github.com/therealdreg/rfsnitch/issues).

### Current probes on the supply

A current probe such as Tektronix's CT-1 is a current transformer: the wire whose current it
measures goes through its core, and it passes only changes, from 25 kHz to 1 GHz [47]. Researchers
measured an FPGA's power with a current probe on its supply wire in 2003 [48], and with a CT-1 in
2009 [49]. An FPGA is a chip whose logic circuits are set by a file loaded into it. A 2021 study
compared the CT-1 with a 2 Ω resistor on an FPGA and on a microcontroller: the CT-1 did better on
the FPGA, and both did well on the microcontroller at the clock speeds tried [50]. Remote CPA labs
for university students started to use a CT-1 in 2020 [51].

Riscure was selling a current probe for side-channel work by 2011 [52]. You cut the supply line and
put the probe in the gap. The steady current and the changes slower than 200 kHz go through a path
of 0.06 Ω. A CT-1 built into the probe picks up the faster changes, and a separate amplifier makes
them 25 dB bigger, about 18 times in voltage. The probe's circuit diagram shows the 0.06 Ω path as a
coil, and across it a capacitor in series with a transformer's primary [52], as in our pickup.
Keysight sells the probe today as the DS1201A [53].

The small capacitors next to a chip's supply pins have been used too. In 2009 Abid Uveys Danis and
Berna Örs attacked AES on an FPGA through the current of such capacitors [54], with a current
transformer [45]. In 2012 Colin O'Flynn and Zhizhang Chen wound 7 turns of thin insulated wire
around a capacitor on an FPGA's supply, a coil that picks up the changes in the current through that
capacitor. Through that coil and an amplifier, their CPA on AES took fewer traces than through a
shunt [45].

### A transformer across a shunt

Mathieu Stephan's 2023 board is the closest to ours [55], [56]. A 10 Ω trimmer, a small adjustable
resistor, is in the supply line, and the steady current goes through it. Across it go a 10 nF
capacitor and the primary of a Mini-Circuits transformer, in series, as our 100 nF and T1-1T-X65+ go
across our 10 Ω shunt. His transformer has an impedance ratio of 1:8, so 50 Ω on its secondary acts
on its primary like 50 / 8 = 6.25 Ω [55]. Two RF amplifiers on the same board, fed by a battery,
follow it. He and Roman Korkikian presented the board at hardwear.io in 2023 [30].

They ran a CPA on the AES hardware of an ESP32 chip, a circuit inside it made for AES, with five
tools. With this board, and with another board of theirs that has no transformer, fewer than 100,000
traces were enough. With the other three, among them a clip-on current probe and a differential
probe, 100,000 were too few [30]. Do not compare those numbers with the 200 to 600 captures of our
CPA lesson: that is another chip, and ours runs AES as a program, one byte after another. They
argued that low noise amplifiers with enough gain let a cheap second-hand oscilloscope do the job
[30]. The board's design files are open, under the MIT license [56], and Stephan sells the board
[55]: $25 at that talk [30].

### Cheap power analysis, and teaching it

Colin O'Flynn's "Power Analysis for Cheapskates" (2012) puts a shunt in an ATmega328P's GND or VCC
line and attacks AES with a DPA script in Python, on AVR chips, the family of our ATmega328P. It
also shows how to build a differential probe for about $20 [44]. His book with Jasper van Woudenberg
has five chapters on power analysis, with a bench lab for DPA and one for SPA [14]. The SPA lab
finds an ATmega328P's password one character at a time with a probe on its shunt, as our SPA lesson
does. At 26C3, the 26th Chaos Communication Congress, in 2009, hunz showed DPA on AES in an AVR with
an oscilloscope. His attack used correlation, as our CPA lesson does [57]. The ScaCheapier workshop
at 35C3 in 2018 showed how to break AES with about 5 euro of equipment and a laptop [58].

NewAE's SCA101 course teaches power analysis step by step, in Jupyter notebooks, pages that mix text
with Python code you can run. They work with ChipWhisperer hardware or with power traces recorded
beforehand. Two of its labs attack a password check [2] and AES firmware [3], as our two lessons do.

Our SPA lesson scores each character as the first lab does, by how far its trace goes from that of
an attempt that can never be right. Our CPA lesson counts the place of the right key guess as
ChipWhisperer's analyzer does [4].

### What rfsnitch adds

rfsnitch is a course for people new to electronics, and it starts from scratch. At its center is an
RF transformer pickup that you solder yourself from parts you can buy: a T1-1T-X65+ and a capacitor.
It goes across a shunt, and you read it on a bench oscilloscope, with or without an amplifier
module. On our boards we measured the pickup next to a 10X probe, a coax cable, a capacitor with no
transformer and NewAE's CW501. We also put NewAE's CW502 amplifier in the module's place. The
firmware source and the Python code are our own, under the MIT license. We know of no other public
course that teaches SPA and CPA step by step through an RF transformer across a supply shunt; if you
know of one, tell us.

We have not compared our pickup with a CT-1, Riscure's probe or Stephan's board, nor our bench with
NewAE's capture hardware. On our benches other cables join the board's ground to the oscilloscope's
("The oscilloscope's ground"), so do not count on the pickup to keep the two apart, or to protect
you from a dangerous board.

Our target does nothing to stop these attacks: "What made this easy, and what a real device changes"
lists what helped us.

### Our talk at 40C3

We present rfsnitch at 40C3, the 40th Chaos Communication Congress, in Hamburg on 28 December 2026:
"Breaking AES for the Price of a Kebab: DIY Side-Channel Power Analysis Without a ChipWhisperer"
[59]. The talk follows this README, the 10X probe first, then the pickup. If you took one of our
PCBs home, "The rfsnitch PCB" says how to use it. What the title means:

- "Breaking AES" is taking the key out of a chip that runs it. The cipher itself is not broken.
- "The Price of a Kebab" is what the pickup's parts cost, a transformer and a capacitor. The
  oscilloscope, its probes, the amplifier, the target board and the rest of the bench cost extra.
  Our oscilloscope alone costs more than the ChipWhisperer-Nano, NewAE's cheapest capture board
  [22].
- "Without a ChipWhisperer" is without NewAE's capture boards, the instruments that record a chip's
  power in an oscilloscope's place [22]. We do use other things of theirs: our target board, the
  CW501, the CW502 and their CW503 supply ("A differential probe: NewAE's CW501", "NewAE's CW502
  amplifier").

ChipWhisperer is a registered trademark of NewAE Technology Inc., and rfsnitch is not one of their
projects.

## References

1. NewAE Technology, "CW304 Notduino Target", ChipWhisperer documentation.
   https://chipwhisperer.readthedocs.io/en/latest/Targets/CW304%20Notduino%20Target.html
2. NewAE Technology, "Part 2, Topic 1, Lab B: Power Analysis for Password Bypass (MAIN)", SCA101
   course, chipwhisperer-jupyter.
   https://github.com/newaetech/chipwhisperer-jupyter/blob/main/courses/sca101/Lab%202_1B%20-%20Power%20Analysis%20for%20Password%20Bypass%20(MAIN).ipynb
3. NewAE Technology, "Part 4, Topic 2: CPA on Firmware Implementation of AES", SCA101 course,
   chipwhisperer-jupyter.
   https://github.com/newaetech/chipwhisperer-jupyter/blob/main/courses/sca101/Lab%204_2%20-%20CPA%20on%20Firmware%20Implementation%20of%20AES%20(MAIN).ipynb
4. NewAE Technology, ChipWhisperer, software/chipwhisperer/analyzer/cpa.py: _pge() and
   _calc_sort_and_rank().
   https://github.com/newaetech/chipwhisperer/blob/94ce5abf010ba276d879042601c2e3ca133a5be0/software/chipwhisperer/analyzer/cpa.py
5. P. Kocher, J. Jaffe, B. Jun, "Differential Power Analysis", Advances in Cryptology, CRYPTO '99,
   LNCS 1666, Springer, 1999, pp. 388-397. https://doi.org/10.1007/3-540-48405-1_25
6. E. Brier, C. Clavier, F. Olivier, "Correlation Power Analysis with a Leakage Model",
   Cryptographic Hardware and Embedded Systems, CHES 2004, LNCS 3156, Springer, 2004,
   pp. 16-29. https://doi.org/10.1007/978-3-540-28632-5_2
7. P. C. Kocher, "Timing Attacks on Implementations of Diffie-Hellman, RSA, DSS, and Other
   Systems", Advances in Cryptology, CRYPTO '96, LNCS 1109, Springer, 1996, pp. 104-113.
   https://doi.org/10.1007/3-540-68697-5_9
8. E. Ronen, C. O'Flynn, A. Shamir, A.-O. Weingarten, "IoT Goes Nuclear: Creating a ZigBee Chain
   Reaction", IEEE Symposium on Security and Privacy, 2017, pp. 195-212.
   https://www.ieee-security.org/TC/SP2017/papers/13.pdf
9. Microchip, "ATmega48A/PA/88A/PA/168A/PA/328/P Data Sheet", DS40002061B, 2020: the overview, the
   pinouts and pin descriptions, the crystal oscillator, the I/O pins' protection diodes, the lock
   and fuse bits, the absolute maximum ratings, the speed grades, the brown-out levels, the ADC's
   supply, the typical supply and programming currents, the instruction set summary, the ordering
   information and the package drawings. https://www.microchip.com/en-us/product/ATmega328P
10. P. Kocher, J. Jaffe, B. Jun, P. Rohatgi, "Introduction to differential power analysis", Journal
    of Cryptographic Engineering 1(1), 2011, pp. 5-27, open access, sections 2 and 6.
    https://doi.org/10.1007/s13389-011-0006-y (a copy is in [stuff/](stuff/))
11. Siglent, SDS1000X-E series digital oscilloscopes, and "Digital Oscilloscopes Programming Guide",
    EN02E: the commands our programs send, and pages 248 and 249 (how codes become volts).
    https://www.siglent.com/int/products-overview/sds1000x-e/ and
    https://oss.siglent.com/English_content/Document/Oscilloscope/SDS1000%20Series%26SDS2000X%26SDS2000X-E_ProgrammingGuide_EN02E.pdf
12. Siglent, "SDS1000X-E & SDS1000X-U Digital Oscilloscope User Manual", UM0101E-E05A, July 2020:
    page III (the protective earth, static electricity), page IX (the power cord and the front panel
    terminals), pages 6 to 8 (compensating a probe, its ground clip on the ground terminal before
    its tip goes on the output), pages 9 and 15 to 17 (the front panel, its knobs and buttons), page
    24 (the frequency counter), page 60 (the trigger sources), page 61 (Auto, Normal and Single),
    pages 64 and 66 (the trigger's coupling and Noise Reject), page 126 (Math, addition or
    subtraction), page 155 (the screen's grid of 14 by 8 divisions) and page 192 (the USB and LAN
    settings).
    https://www.siglent.com/wp-content/uploads/2024/08/SDS1000X-ESDS1000X-U_UserManual_UM0101E-E05A.pdf
13. Tektronix, "ABCs of Probes", primer 60W-6053-17, June 2024: pages 4 and 5 (safety), 18 and 19
    (active probes, differential measurements), 21 (floating measurements, floating the
    oscilloscope) and 32 (static discharges).
    https://download.tek.com/document/ABCs-of-Probes-Primer-60W-6053-17.pdf
14. J. van Woudenberg, C. O'Flynn, "The Hardware Hacking Handbook: Breaking Embedded Security with
    Hardware Attacks", No Starch Press, November 2021: chapter 2 (Digital Oscilloscope) and
    chapters 8 to 12 (power analysis).
    https://nostarch.com/hardwarehacking
15. T. Fischl, USBasp, and its Readme.
    https://www.fischl.de/usbasp/ and https://www.fischl.de/usbasp/Readme.txt
16. AVRDUDE, and its manual for version 8.1: section A.1.4.2, "Linux USB Permissions".
    https://github.com/avrdudes/avrdude and https://avrdudes.github.io/avrdude/8.1/avrdude_34.html
17. Zadig. https://zadig.akeo.ie/
18. FTDI, "VCP Drivers". https://ftdichip.com/drivers/vcp-drivers/
19. Arduino, ArduinoCore-avr, release 1.8.8: bootloaders/optiboot/optiboot_atmega328.hex (optiboot,
    under the GNU General Public License), and the Makefile in the same folder, whose lines 219 to
    222 set 16 MHz and 115200 baud for it.
    https://github.com/arduino/ArduinoCore-avr/blob/1.8.8/bootloaders/optiboot/optiboot_atmega328.hex
20. GCC (avr-gcc) and AVR-LibC. https://gcc.gnu.org/ and https://github.com/avrdudes/avr-libc
21. Siglent, "SIGLENT Probe Data Sheet", EN02C, and an older edition, "SIGLENT Series Probe", which
    also gives the 1X bandwidth, in a copy at a distributor: the PP215 on the second page of each.
    https://oss.siglent.com/English_content/Document/Oscilloscope/Probe_DataSheet_EN02C.pdf and
    https://www.welectron.com/mediafiles/datasheets/siglent/Siglent_Probe_Datasheet-Web.pdf
22. NewAE Technology, "Overview and Comparison", Capture, ChipWhisperer documentation.
    https://chipwhisperer.readthedocs.io/en/latest/Capture/overview.html
23. National Institute of Standards and Technology, "Advanced Encryption Standard (AES)", FIPS
    197-upd1, 2001, updated 9 May 2023. https://doi.org/10.6028/NIST.FIPS.197-upd1 (a copy is in
    [stuff/](stuff/))
24. J. Daemen, V. Rijmen, "AES Proposal: Rijndael", document version 2, AES algorithm submission,
    September 1999, section 5.1.
    https://csrc.nist.gov/csrc/media/projects/cryptographic-standards-and-guidelines/documents/aes-development/rijndael-ammended.pdf
25. National Institute of Standards and Technology, Cryptographic Algorithm Validation Program:
    L. E. Bassham III, "The Advanced Encryption Standard Algorithm Validation Suite (AESAVS)",
    2002, and the AES Known Answer Test vectors, KAT_AES.zip.
    https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/block-ciphers
26. PyCryptodome. https://www.pycryptodome.org/
27. K. Papagiannopoulos, N. Veshchikov, "Mind the Gap: Towards Secure 1st-Order Masking in
    Software", Constructive Side-Channel Analysis and Secure Design, COSADE 2017, LNCS 10348,
    Springer, 2017, pp. 282-297, section 3.3. https://doi.org/10.1007/978-3-319-64647-3_17 (the
    authors' version: https://eprint.iacr.org/2017/345)
28. J. L. Massey, "Guessing and Entropy", Proceedings of the 1994 IEEE International Symposium on
    Information Theory, Trondheim, Norway, June 1994, p. 204.
    https://doi.org/10.1109/ISIT.1994.394764
29. F.-X. Standaert, T. G. Malkin, M. Yung, "A Unified Framework for the Analysis of Side-Channel
    Key Recovery Attacks", Advances in Cryptology, EUROCRYPT 2009, LNCS 5479, Springer, 2009,
    pp. 443-461, section 3.1. https://doi.org/10.1007/978-3-642-01001-9_26 (section 4.1 in the
    extended version: https://eprint.iacr.org/2006/139)
30. R. Korkikian, M. Stephan, "Understanding physics to break AES encryption with custom
    side-channel hardware", hardwear.io Netherlands, 3 November 2023: slides 4, 34, 38, 49, 53, 56,
    57 and 60, in a copy archived in 2024, and the video.
    https://web.archive.org/web/20240519183508/https://www.hardwear.io/netherlands-2023/presentation/understanding-physic-to-break-aes-encryption-with-custom-side-channel-hardware.pdf
    and https://www.youtube.com/watch?v=22qQDQXWq4E
31. Mini-Circuits, "Plug-In RF Transformer T1-1T-X65+", data sheet, Rev. C.
    https://www.minicircuits.com/pdfs/T1-1T-X65+.pdf
32. NewAE Technology, "CW501 Differential Probe", ChipWhisperer documentation.
    https://chipwhisperer.readthedocs.io/en/latest/Tools/CW501%20Differential%20Probe.html
33. Bus Pirate, "Hardware Design (6 REV 2)" and the command reference.
    https://docs.buspirate.com/docs/hardware/bp6rev2/hardware/ and
    https://docs.buspirate.com/docs/command-reference/
34. Mill-Max, catalog page 165: pin receptacles for 0.015 in to 0.025 in pins, series 0132.
    https://www.mill-max.com/sites/default/files/external/catalog/2021-02/153-201.pdf
35. ITU-R, Recommendation BS.450-4, "Transmission standards for FM sound broadcasting at VHF",
    October 2019: the deviation, the pre-emphasis and the stereo pilot.
    https://www.itu.int/rec/R-REC-BS.450-4-201910-I/en
36. NewAE Technology, "Simple Differential Probe" (NAE-DIFFPROBE), product data sheet NAE-HPROBE-15,
    last updated 13 February 2018: pages 1 and 2 (its features, usage and power), page 3 (its
    schematic) and page 4 (its typical bandwidth).
    https://media.newae.com/datasheets/NAE-DIFFPROBE_datasheet.pdf
37. NewAE Technology, "CW503 Probe Power Supply", ChipWhisperer documentation.
    https://chipwhisperer.readthedocs.io/en/latest/Tools/CW503%20Probe%20Power%20Supply.html
38. Analog Devices, "AD8129/AD8130 Low Cost 270 MHz Differential Receiver Amplifiers", data sheet,
    Rev. C: pages 3, 5 and 7 (the differential operating range), pages 4, 6 and 8 (the input bias
    current) and table 4 (the absolute maximum ratings).
    https://www.analog.com/media/en/technical-documentation/data-sheets/AD8129_8130.pdf
39. NewAE Technology, "CW502 Low Noise Amplifier", ChipWhisperer documentation: its power, typical
    performance and schematic.
    https://chipwhisperer.readthedocs.io/en/latest/Tools/CW502%20Low%20Noise%20Amplifier.html
40. NXP Semiconductors, "BGA2801 MMIC wideband amplifier", product data sheet, Rev. 5, 13 July
    2015: table 4 (limiting values) and table 9 (input power at 1 dB gain compression), in a copy
    archived in 2025.
    https://web.archive.org/web/20251012163939/https://www.nxp.com/docs/en/data-sheet/BGA2801.pdf
41. Murata, "Why does acoustic noise occur in ceramic capacitors, and does this have any effect on
    reliability?", Capacitors FAQ.
    https://www.murata.com/en-us/support/faqs/capacitor/ceramiccapacitor/char/0020
42. Murata, "What is the difference in the features and applications between the high dielectric
    type (X5R/X6S/X7R etc.) and the temperature compensating type (COG/U2J etc.)?", Capacitors FAQ.
    https://www.murata.com/en-us/support/faqs/capacitor/ceramiccapacitor/char/0017
43. Panasonic Industry, "Thin Film vs. Thick Film Resistors: An Engineer's Complete Guide", 2026.
    https://industrial.panasonic.com/sa/ds/ss/technical/b29
44. C. O'Flynn, "Power Analysis for Cheapskates", white paper, Black Hat Abu Dhabi 2012: pages 14 to
    17, 25, 26 and 31.
    https://media.blackhat.com/ad-12/O'Flynn/bh-ad-12-for-cheapskates-o'flynn-WP.pdf
45. C. O'Flynn, Z. Chen, "A Case Study of Side-Channel Analysis Using Decoupling Capacitor Power
    Measurement with the OpenADC", Foundations and Practice of Security, FPS 2012, LNCS 7743,
    Springer, 2013, pp. 341-356, sections 5 and 6. https://doi.org/10.1007/978-3-642-37119-6_22 (the
    authors' copy, archived in 2016:
    https://web.archive.org/web/20160322013915/http://newae.com/files/OFLYNN_FPS_2012_web.pdf)
46. S. P. Skorobogatov, "Semi-invasive attacks: A new approach to hardware security analysis",
    technical report UCAM-CL-TR-630, University of Cambridge, Computer Laboratory, April 2005, based
    on his PhD thesis: section 4.4, pages 58 and 59.
    https://www.cl.cam.ac.uk/techreports/UCAM-CL-TR-630.pdf
47. Tektronix, "CT-1 and CT-2 Current Transformer Instructions", 070-7957-02: pages 2, 6 and 9.
    https://download.tek.com/manual/070795702web.pdf
48. S. B. Örs, E. Oswald, B. Preneel, "Power-Analysis Attacks on an FPGA: First Experimental
    Results", Cryptographic Hardware and Embedded Systems, CHES 2003, LNCS 2779, Springer, 2003, pp.
    35-50, section 4.2. https://doi.org/10.1007/978-3-540-45238-6_4
49. R. Velegalati, J.-P. Kaps, "DPA Resistance for Light-Weight Implementations of Cryptographic
    Algorithms on FPGAs", Field Programmable Logic and Applications, FPL 2009, IEEE, 2009,
    pp. 385-390, section 4.3. https://doi.org/10.1109/FPL.2009.5272260
50. D. Bellizia, B. Udvarhelyi, F.-X. Standaert, "Towards a Better Understanding of Side-Channel
    Analysis Measurements Setups", Smart Card Research and Advanced Applications, CARDIS 2021,
    LNCS 13173, Springer, 2022, pp. 64-79, sections 3.2 to 4.
    https://doi.org/10.1007/978-3-030-97348-3_4 (the authors' copy:
    https://perso.uclouvain.be/fstandae/PUBLIS/269.pdf)
51. A. Abdulgadir, J.-P. Kaps, A. Salman, "Enhancing Information Security Courses With a Remotely
    Accessible Side-Channel Analysis Setup", Great Lakes Symposium on VLSI, GLSVLSI 2022, ACM,
    2022, pp. 531-536, section 3. https://doi.org/10.1145/3526241.3530347 (the authors' copy:
    https://cryptography.gmu.edu/download.php?docid=2676)
52. Riscure, "Current Probe", Inspector data sheet, 2011: pages 2 to 4, in a copy archived in 2013.
    https://web.archive.org/web/20130606041557/http://www.riscure.com/benzine/documents/CurrentProbe.pdf
53. Keysight Technologies, "DS1201A Passive Current Probe", data sheet, 2024.
    https://www.keysight.com/content/dam/keysight/en/doc/ungate/data-sheets/DS1201A-Passive-Current-Probe.pdf
54. A. U. Danis, B. Örs, "Differential power analysis attack considering decoupling capacitance
    effect", European Conference on Circuit Theory and Design, ECCTD 2009, IEEE, 2009, pp. 359-362
    (abstract). https://doi.org/10.1109/ECCTD.2009.5274996
55. M. Stephan, "Using a Balun for Current-Based Side Channel Attacks", 31 October 2023.
    https://www.limpkin.fr/index.php?post/2023/10/26/Using-a-1%3A8-Balun-for-Current-Based-Side-Channel-Attacks
56. M. Stephan, side_channel_amplifier, design files, MIT license.
    https://github.com/limpkin/side_channel_amplifier
57. hunz, "Finding the key in the haystack: A practical guide to Differential Power Analysis", 26C3,
    30 December 2009, and its slides: page 20.
    https://fahrplan.events.ccc.de/congress/2009/Fahrplan/events/3631.en.html and
    https://fahrplan.events.ccc.de/congress/2009/Fahrplan/attachments/1502_dpa_slides_26c3.pdf
58. A. Spruyt, A. Milburn, "ScaCheapier: Power Side Channel Analysis on the cheapiest", workshop,
    35C3, December 2018.
    https://events.ccc.de/congress/2018/wiki/index.php/Session:ScaCheapier
59. David Reguera Garcia aka Dreg, Clara Contreras Nevares aka Skayara, "Breaking AES for the Price
    of a Kebab: DIY Side-Channel Power Analysis Without a ChipWhisperer", 40C3, 28 December 2026.
    https://fahrplan.events.ccc.de/congress/2026/fahrplan/event/40c3-2800-breaking-aes-for-the-price-of-a-kebab-diy-side-channel-power-analysis-without-a-chipwhisperer/

Our Python code is built on NumPy, PyVISA and PyVISA-py, PyUSB, libusb, libusb-package and
pySerial, and plot_spa.py also on Matplotlib.
