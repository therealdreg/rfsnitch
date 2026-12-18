# rfsnitch

rfsnitch shows how to read a secret from the power a microcontroller uses. A small resistor in the
chip's supply turns its current into a voltage, and an oscilloscope records it. The lessons do that
on the simplest bench: a Notduino built from NewAE's kit as it ships [1], an oscilloscope and two
passive probes, one at 10X on the chip's end of that resistor and one for the trigger. The parts
after them build on it: our pickup, a small transformer that passes the changes of that voltage to
an amplifier, a faster clock, a differential probe and real boards. Everything here is for learning,
one step at a time, with real measurements.

Some of the ideas come from NewAE's ChipWhisperer project: our target board is their CW304 Notduino
[1], their password bypass lab [2] attacks a password check like ours, their CPA lab [3] attacks
AES firmware as our CPA lesson does, and we count the place of the right key guess as their
analyzer does [4]. The code and the firmware source here are our own, under the MIT license; the
.hex files also hold AVR-LibC's start-up and watchdog code, under its own license.

## Words you will meet

These come up all through the lessons:

- A microcontroller is a small computer in one chip. We attack an ATmega328P and call it the chip;
  the target is the chip on its board.
- Voltage is the electric push between two points, in volts (V): 1 mV is a thousandth of a volt.
  Current is how much electric charge flows each second, in amperes (A): 1 mA is a thousandth of an
  ampere. Power is voltage times current.
- A resistor holds back the current, and its size is in ohms (Ω): 1 MΩ is a million ohms.
- VCC is the plus side of a supply, 3.3 V on our board. GND (ground) is the point a circuit calls
  0 V and measures its other voltages from: on our board, the supply's minus side.
- Firmware is the program that runs inside a chip.
- A pin is one of the chip's metal legs. It is high when the chip puts its supply's voltage on it,
  and low at 0 V.
- 1 µs is a millionth of a second, and 1 ns a thousandth of a µs. A frequency counts how many times
  a second something repeats: 1 kHz is a thousand times a second, and 1 MHz a million.
- An oscilloscope (scope for short) draws a voltage against time. It measures the voltage many
  times a second, and each measurement is a sample: 500 MSa/s means 500 million samples a second,
  one every 2 ns. Its screen has a grid, and each square is a division: at 0.2 V per division, a
  square is 0.2 V tall, and at 2 µs per division it is 2 µs wide. Its inputs are channels, and
  ours uses channel 1. Its bandwidth limit is a filter that weakens what is faster than a set
  frequency, such as 20 MHz. One recording is a capture, and the line it draws is a trace: a
  power trace when it follows a chip's current.
- A probe takes a point of the board to an input of the oscilloscope. Ours have a switch: at 10X the
  probe divides the voltage by 10 on its way, and at 1X it passes the voltage as it is. A passive
  probe, like ours, has no amplifier inside.
- A multimeter measures the voltage between its two leads, or, on its ohms range, the resistance
  between them.
- A header is a row of metal pins on a board. A jumper is a small plastic cap that joins two pins.
  Jumper wires are short wires with a socket at each end, which fit on such pins. A test point is a
  hole in the board where you solder a loop for a probe's hook to hold.
- The Notduino's parts carry names printed next to them on the board: R1 is a resistor, JP2 a
  header, T.VCC a test point. The schematic in "The board" shows how they connect.
- A USB-serial adapter lets the PC talk to the chip through a serial port, one bit after another:
  its TX pin sends and its RX pin receives.
- A coax cable is a wire inside a round shield. SMA and BNC are round connectors for it: SMA is
  small and screws on, and each input of the oscilloscope is a BNC. A 50 Ω terminator is a small
  plug that puts 50 Ω across an input: the amplifier of our pickup needs one ("The amplifier and the
  50 Ω load"), a passive probe does not.
- Decibels (dB) measure a ratio: 20 dB is 10 times in voltage, and 60 dB is 1,000 times.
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
1996 that the time an operation takes can give a key away [5], and in 1999, with Joshua Jaffe and
Benjamin Jun, that the power a chip uses can too [6]: that is power analysis. Our chip's supply
stays near 3.3 V, so the power it uses rises and falls with its current, and we measure the
current. Simple Power Analysis (SPA) reads the secret from the shape of the power traces, as the
SPA lesson does. Differential Power Analysis (DPA) [6] and Correlation Power Analysis (CPA) [7]
find it with statistics over many captures, as the CPA lesson does.

### Why the current follows the work

A microcontroller works in tiny steps, one at each tick of its clock, and ours ticks 8 million
times a second (8 MHz). The ATmega328P is a CMOS chip [8]: it is built from transistors, tiny
switches that turn on and off. Each time one switches, a little electric charge moves, and the
current the chip takes from its supply changes with it [9]. At every tick many switches move at
once, so the current comes in a short burst at every tick. Different work moves different switches:
an addition, for example, may use other circuits than moving a value into a register, a tiny memory
inside the chip, so the two can draw different currents [9]. The data counts too, as "The power
follows the data" shows on our chip in the CPA lesson.

So the current gives away what the chip does and the data it works on. In the SPA lesson the
password check stops at the first wrong character, and the current shows when it stops: we try each
character in turn and keep the one that keeps the chip busy longer. In the CPA lesson the chip works
on bytes made from the key and the message, and the current follows how many of their bits are 1:
the attack guesses each byte of the key, predicts those bits for every capture, and keeps the guess
whose predictions rise and fall with the current.

### From the current to the screen

These parts turn the chip's current into a voltage and carry its changes to the oscilloscope, joined
as the drawing shows. It is the bench of the lessons:

![The probe on T.VCC and the trigger probe, drawn](docs/img/setup_probe.png)

### The shunt turns the current into a voltage

An oscilloscope measures voltage, so the current has to become a voltage first. A resistor does
that: the voltage across it, between its two ends, is the current through it times its resistance, V
= I × R (Ohm's law). On the Notduino the shunt is R1, a 51 Ω resistor in the wire that feeds the
chip's VCC pin, so the current the chip takes through that pin goes through the shunt, and a steady
extra milliampere makes 51 mV more across it. The chip then gets a little less than 3.3 V, so the
shunt must stay small. The shunt is the part that senses the current: everything between it and the
oscilloscope only carries the changes of its voltage. Water in a pipe gives the same picture:

![A shunt and Ohm's law, next to water in a narrow pipe](docs/img/concept_shunt.png)

### The capacitor

A capacitor is two metal plates with an insulator between them, so no current can cross it. When
the voltage across it changes, charge piles up on one plate and leaves the other, and while that
happens a current flows in the wires on both sides. When the voltage stops changing, the current
stops. So a capacitor in series, one after the other with something else in the same wire, lets
changes through and blocks a current that stays steady, called DC (direct current). A stretchy wall
across a water pipe does the same:

![A capacitor as a stretchy wall in a water pipe](docs/img/concept_capacitor.png)

In a signal's path, a capacitor passes the changes and stops the steady part. The oscilloscope's AC
coupling (AC is for alternating current, the part that changes), which the lessons use with the 10X
probe, is a capacitor in its input:

![What a capacitor in series lets through](docs/img/concept_ac.png)

A capacitor's size is in farads: 1 µF is a thousand nF, and 1 nF is a thousand pF. On our benches,
capacitors also do these jobs:

- An optional 100 nF from the USB-serial adapter's DTR pin, which the PC can switch, to the chip's
  RESET pin, which restarts the chip, passes only DTR's change: when the PC turns DTR on, RESET gets
  a short pulse, and the chip restarts once. The adapter of the lessons goes to RESET with no
  capacitor, and "The serial adapter" says what that changes.
- The two 22 pF next to the crystal, the part that sets the speed of the chip's clock, let it run:
  the chip's data sheet recommends two equal ones of 12 pF to 22 pF [8].

### The oscilloscope and the trigger

While it waits for the signal at its trigger input, EXT, to rise, an oscilloscope samples all the
time; then it keeps only a stretch of time around that moment, some of it from before. "The trigger"
shows the pulse our firmware puts on pin PC0 for this, and a probe takes that pin to EXT. A chip in
a real product gives no such pulse; ours does, to keep the lessons simple. The PC sets the
oscilloscope up and reads each capture over USB or the LAN (a local network). It also talks to the
chip through the USB-serial adapter: spa.py sends password attempts, cpa.py sends messages to
encrypt, and both read the chip's answers. They are the programs of the two lessons.

### The oscilloscope records a window of voltages

The oscilloscope records each sample as a whole number, a code, and its codes cover only a window of
voltages: the volts per division sets how tall the window is, and the offset where it sits (a
positive offset moves the window down and the trace up on the screen). On our SDS1202X-E the window
is about 10 divisions tall, a little taller than the screen's 8 divisions [10], so a trace that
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

A probe shows the voltage at its tip against its ground clip, the clip at the end of the wire at its
side, its ground lead. On the board, every ground clip goes on GND. A ground clip on any other point
can join that point to GND through the oscilloscope: a short circuit.

### Every ground clip is the same wire

Each input of the oscilloscope (channel 1, channel 2 and EXT) is a BNC socket: a contact in the
middle for the signal, and a metal ring round it. Inside, a metal frame joins every ring. The mains
cable, the cable to the wall socket, has an earth wire that joins that frame to the socket's earth
contact, and through the building's wiring to earth [10]. On a probe, every metal part you can
touch, except its tip and the pin inside its plug, is joined to the ring of its plug, its ground
clip too [11]. So on ours every ground clip is the same wire, the oscilloscope's ground, whatever
input its probe is in, and so is the shield of every coax cable on an input. Most oscilloscopes are
built this way; the few made to float away from earth say so in their manual [11].

The board's GND is a different wire until something joins the two. On the bench of the lessons both
probes' ground clips and the USB cables do: the clips sit on the board's GND, and the oscilloscope
and the serial adapter, which powers the board, both go to the PC by USB.

![Every ground clip is the same wire](docs/img/ground_one_wire.png)

### A ground clip on anything but GND makes a short circuit

Two ground clips on two points at different voltages join those points through the oscilloscope, and
a current flows through it [12]. That is a short circuit: a path that holds back almost no current,
so a large current can flow, and it can damage the board or the probe [12].

One clip alone makes the same short when the board's GND already reaches the oscilloscope's ground,
as it does on our bench. So never put one probe across the shunt, its tip on one end and its clip on
the other. Both ends sit near the supply's 3.3 V, and the clip would join either of them to GND
through the oscilloscope. Keep to the rule even where nothing seems to join the two grounds: the
earth wires of a desktop PC and of the oscilloscope can join them, and so can one more cable or
probe. A multimeter on its own battery, set to DC volts with its red lead in the socket marked V,
and with no other cable, is joined to nothing else, and on volts its leads let almost no current
through, so its two leads can go across the shunt, as "Check the supply and the clock" does in the
part on 16 MHz.

![A ground clip on the shunt makes a short circuit](docs/img/ground_short.png)

### Never cut the earth off

Some people cut the oscilloscope's earth off, so that its ground no longer joins earth and its clip
can go anywhere [11]. Do not do it. The oscilloscope's ground, with every ring, every metal part and
every ground clip, then takes the voltage of whatever the clip touches, measured against earth. On a
circuit fed from the mains that can be hundreds of volts [11]: if you touch that metal while you
touch anything joined to earth, such as another instrument's metal, a current goes through you, "a
dangerous or deadly shock hazard" [11]. With the earth cut off, the oscilloscope's USB cable still
joins its ground to the PC's: a laptop on its battery then takes the clip's voltage too, on its
metal and its ports, and a desktop PC with an earthed plug, joined to earth by its mains cable,
joins the clip's point to earth through the USB cable, a short circuit. Plug the oscilloscope into a
socket with an earth contact, as its manual asks [10]. A power strip or plug adapter with no earth
contact cuts the earth off as a cut wire does [10]. Most earthed plugs carry the earth as a third
pin or as metal strips on their sides, but a contact you can see does not prove that the socket's
earth is wired: a plug-in socket tester shows it.

![With the earth cut off, the oscilloscope's metal takes the clip's voltage](docs/img/ground_no_earth.png)

### Across the shunt with two probes and Math

With two probes you can see the voltage across the shunt: both clips on GND, one tip on each end,
and the oscilloscope's Math function subtracts channel 2 from channel 1, point by point [10]. That
works for slow signals far above the noise [11], but the chip's changes are fast and small.

A movement shared by both ends of the shunt is the common mode, such as the supply moving each time
an LED on it blinks ("Noise on purpose: the LED"). Math takes it out only as far as the two probes
and the two channels match: if channel 1 reads 1 % higher than channel 2, 1 % of the common mode
stays. They never match exactly, in gain or in delay, and the faster the common mode changes, the
more of it stays [11].

The lessons measure with one probe, on the chip's end of the shunt against GND, on a board whose
capacitors keep the supply's end of the shunt nearly still ("The board"). Our pickup and a
differential probe, later, read across the shunt with no ground clip on it ("A differential probe,
and the pickup").

![Across the shunt with two probes and Math](docs/img/ground_math.png)

### Good habits

- Plug the probe into the oscilloscope first, then clip its ground on GND (on the Notduino, the GND
  test point next to the RST button, as "The probes" shows), then put its tip on the point. Take it
  off the other way round: the tip first, then the ground clip, then the plug [11].
- As far as you can, move probes and clips with the board off [12]: unplug the serial adapter from
  the PC first.
- Never leave a ground clip hanging loose: it is the oscilloscope's ground, and it can swing onto a
  pin [11]. Keep a probe you do not use away from the board.
- Tape the probes' cables and any coax cable to the table, or weigh them down, and leave each ground
  lead as the setup asks. A probe's cable that hangs off the table can catch on your clothes and
  pull the board and the oscilloscope off it [12], and so can a coax cable. A probe that moves can
  also slip off its test point, as "The probes" shows.
- Never probe inside anything that plugs into a wall socket, such as a phone charger: parts of it
  can sit hundreds of volts away from earth [11], and a ground clip there shorts them to earth
  through the oscilloscope.

## With only an oscilloscope

The lessons need only this: a Notduino built from NewAE's kit with its 51 Ω shunt, an oscilloscope,
a 10X probe on channel 1 and a second probe for the trigger. NewAE's guide describes this use,
without their own capture hardware: "the SMA connector is used to connect to the regular
oscilloscope" [1]. That connector carries the chip's end of the shunt, measured against GND, when a
jumper joins pins 2 and 4 of JP2. We put the probe straight on that point instead, the T.VCC test
point: that needs only a passive probe. A coax cable from the SMA connector picks up less radio, and
"Less noise: a ground spring or a coax cable" tries it later. The ideas are the ones of "How it
works". You set the bench up once, in the order of the sections below, and the two lessons after
this part run on it.

This is the bench of the lessons, ready to run:

![The bench of the lessons, with both probes on](docs/img/plain_standard_bench.jpg)

Our board, built from NewAE's kit as it ships; the tape at its corner says 51 Ω, its shunt. The
serial adapter's wires go into JP4, top right. The 10X probe of channel 1 comes in from the right,
its hook low on the loop of the T.VCC test point. The trigger probe comes in from below, its hook on
the loop of the T.TRIG test point. Both ground clips bite the GND test point next to the RST button.
"The probes" says how to put them on.

### You need

- A Notduino built from NewAE's CW304 kit [1] as NewAE ships it, with all its capacitors and its 51
  Ω shunt at R1. The kit has no crystal: you add an 8 MHz crystal and two 22 pF capacitors ("Build
  the board"). You solder, so you need a soldering iron, solder, side cutters to trim the legs and,
  to take a part out, desoldering braid.
- For JP6, the ISP header, a six-pin shrouded header: a box around the pins with a notch in one
  side, which takes a keyed plug only one way round. The kit's parts list has none [1].
- A USBasp [13], a programmer that writes a new chip's settings and its bootloader once, through
  JP6, with an adapter from its 10-pin cable to 6 pins ("A new chip").
- A USB-serial adapter that works at 3.3 V, has a DTR pin and gives 3.3 V on a supply pin, which
  powers the board ("The serial adapter" shows ours). If it has a switch or a jumper for 3.3 V and 5
  V, set it to 3.3 V: a pin of the chip may not see more than its supply plus 0.5 V [8]. A 100 nF
  capacitor for DTR is optional: the Notduino's serial header has none, and "The serial adapter"
  says what it changes.
- An oscilloscope with an EXT trigger input, and two passive probes: one at 10X for channel 1, one
  for the trigger. spa.py and cpa.py drive the Siglent SDS1202X-E [14], ours, over USB or the LAN; we
  have tried it on firmware 1.3.28 only. With another oscilloscope you write its driver in Python
  first: [rfsnitch/scopes/template.py](rfsnitch/scopes/template.py) says what it needs.
- A multimeter, for the checks on the way.
- USB cables for the adapter, the USBasp and the oscilloscope, and jumper wires.
- Optional, for less noise: the probe's ground spring, if it came with one, or a coax cable from SMA
  to BNC and a jumper ("Less noise: a ground spring or a coax cable").
- Programs: Git (https://git-scm.com/), Python 3.11 to 3.15 (https://www.python.org/downloads/, we
  use 3.14), avrdude [15] and, on Windows, Zadig [16]. To build the firmware yourself, avr-gcc and
  AVR-LibC [17].

We run it on Windows 11. The code is written for Linux and macOS too, but we have not run it on them
yet. On Windows, type the commands below in PowerShell or the Command Prompt: Git Bash drops the
backslashes of `venv\Scripts\python`. To open PowerShell, type PowerShell in the Start menu and
press Enter. In it, `cd` followed by a folder's name goes into that folder, and `cd ..` goes back
out.

### The board

![The Notduino's schematic](stuff/cw304_schematic.png)

This is the kit's schematic, by NewAE [1]; a copy is in [stuff/](stuff/), under the Apache License
2.0. Points that carry the same name, such as VTARG, are joined. VTARG is the board's supply, which
JP6 calls VTG, and the schematic's TID1 and TID2 on JP4 are the pins printed RXD and TXD on the
board. The schematic names the chip's family; the kit's chip is an ATmega328P, which one data sheet
covers with the others [8]. Follow the supply from JP4 pin 2, where the serial adapter feeds it, to
the chip:

1. C7, a 220 µF electrolytic capacitor [1], and C5 sit at the input, with the T.+3.3V test point.
2. R5, 51 Ω, comes next.
3. After R5 sit C6, the other 220 µF electrolytic, and the small ceramic capacitors C4, C3, C2 and
   C1. C1 is at AVCC, which powers the chip's analog parts and its pins PC0 to PC3 [8], the
   trigger pin among them; the board takes AVCC from this side of R1.
4. Then R1, the shunt, drawn just above JP2, and the chip's VCC pin, pin 7, with the T.VCC test
   point. Between R1 and the chip there is no capacitor at all.

Most of our drawings leave R5, C2 to C7 and T.+3.3V out to keep them simple, but the kit has
them all:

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
goes through R1 and shows at T.VCC. A capacitor between R1 and the chip would give the jumps
itself, and they would not go through R1: the shunt would see only their average. That is why all
the capacitors are on the supply's side of the shunt and none on the chip's side. The current
into AVCC, the trigger pin's included, comes from R1's other end and does not go through R1.

A probe that measures against GND has a drawback: it also sees any movement of the whole supply, the
common mode of "Across the shunt with two probes and Math". Here the capacitors keep the supply's
end of R1 nearly still, so what moves T.VCC is mostly the chip; "Along the supply" shows it on our
board.

### The shunt's size

The kit's shunt is 51 Ω: each milliampere of the chip makes 51 mV across it, and more current pulls
T.VCC down. With no amplifier, the probe needs all the signal it can get, so the larger shunt suits
this setup.

That voltage comes out of the chip's supply. Our serial adapter gives about 3.2 V, and T.VCC read
3.07 V on a multimeter (3.08 V on the oscilloscope in DC): R5 and R1 take the rest, and each jump of
the chip's current pulls T.VCC down a little more, for a moment. The data sheet lets the chip run at
up to 4 MHz from 1.8 V, 10 MHz from 2.7 V and 20 MHz from 4.5 V, and in between the voltage it needs
rises evenly, so at 8 MHz it needs 2.4 V [8]. The fuses, settings that "A new chip" writes into the
chip, also make it reset itself when its supply falls below a level between 2.5 V and 2.9 V, which
depends on the chip [8]. A larger shunt, or more current through it, brings T.VCC closer to those
limits: an LED on one of the chip's pins, or a faster clock, which takes more current and needs more
voltage, 3.8 V at 16 MHz by the same reckoning. Below them, the chip resets, or runs where its data
sheet promises nothing. With an amplifier to make the signal bigger, a smaller shunt is enough and
leaves the chip more of its supply: our pickup, later, uses 10 Ω. "The probes" says how to check
T.VCC. Through a coax cable, a bigger shunt helped spa.py without `--low-pass` and did not help
cpa.py; with `--low-pass` the 10 Ω shunt did at least as well ("A bigger shunt: more signal, and
more noise").

### Build the board

Solder the kit as the "Kit Assembly" part of NewAE's guide says [1]. The kit's five 100 nF ceramic
capacitors fill C1 to C5, although the schematic marks C3 to C5 as 1u. Some parts go in one way
round only [1]:

- The flat edge of each LED goes on the flat mark printed on the board.
- C6 and C7 have their negative leg marked on their side. It goes in the hole with the "−" mark, a
  short bar printed by one of the two holes, so that the negative legs of the two face each other.
- The 20-pin shrouded header goes with its notch on the mark printed on the board.

Solder the 28-pin socket with its notch on the notch printed at one end of IC1's outline, and put
the chip in with its notch at that same end. Then add what the kit lacks: an 8 MHz crystal at Q1
and two 22 pF capacitors at C8 and C9, parts with wire legs (through-hole), as in the photos, and
the six-pin shrouded header at JP6. Solder that header with its notch toward the USR button, S1, as
on ours in the photo below: the six-pin plug of our USBasp's adapter has a key that fits the notch,
so it goes in only one way. With plain pins at JP6 the plug fits either way round, which is why
"You need" asks for the shrouded header.

Then solder a loop into three test points, for the probes' hooks and clips to hold: T.VCC, T.TRIG
and the GND point next to the RST button. NewAE's guide says the test points "can be made using a
cut-off resistor lead" [1]: a loop of it soldered into the hole. At T.VCC and T.TRIG ours are
ready-made test points, a metal loop on a white plastic base, and at that GND point a loop of bare
wire, as the photo below shows. Ours also have loops at T.+3.3V and at a second GND point, next to
X1, which the lessons do not use.

Put no jumper on JP2, JP8 or JP9. NewAE's guide asks to remove the jumpers of JP8 and JP9 when a
crystal is fitted [1], and the probe needs none on JP2. One jumper must never go on while you
measure: across the two pins of JP2's row next to R1, it shorts R1, and NewAE shows it only for
clock glitching, with no power measurement [1]. Later, the coax cable of "Less noise: a ground
spring or a coax cable" needs a jumper on JP2's pins 2 and 4.

![The shrouded header on JP6](docs/img/plain_icsp.jpg)

The shrouded header on JP6, its notch toward the USR button, and the loops of T.TRIG and T.VCC on
their white bases and of the GND point next to RST.

X1 and X2, the two SMA connectors, carry the same signal: their centers are joined, and JP2's middle
row goes to both. What each position of JP2 does, and what JP8 and JP9 do:

![JP2's positions and the two SMA connectors, drawn](docs/img/setup_jp2.png)

![JP8, JP9 and the crystal, drawn](docs/img/setup_clock.png)

Later parts swap some of these parts on other boards of ours: the shunt at R1, the crystal at Q1,
and what sits at C3 and C6. Pin receptacles soldered in those holes let a part plug in and come out
("A second board, with only C1 on its supply"). The lessons need none: solder the kit's parts
straight in.

### What to install on Windows

- Git (https://git-scm.com/), Python 3.11 to 3.15, the code and the Python packages, as "Get the
  code" and "Install the Python packages" say; without Git, "Get the code" says how to download the
  files.
- avrdude 8.3 [15]: its Windows zip is `avrdude-v8.3-windows-x64.zip`, on
  https://github.com/avrdudes/avrdude/releases/tag/v8.3. The same page has the builds for Linux and
  macOS. "A new chip" says how to run it.
- Zadig [16], for the USB driver of the USBasp ("A new chip" below) and of the oscilloscope ("Let
  Python reach the oscilloscope").
- The serial adapter's driver: if the adapter does not show up under Ports (COM & LPT) in Device
  Manager (right-click the Start button, then Device Manager), install the driver of its chip's
  maker. Ours has an FTDI chip: FTDI's VCP driver [18].

Plug the oscilloscope's USB port, at its back, into the PC.

### Get the code

```
git clone https://github.com/therealdreg/rfsnitch
cd rfsnitch
```

Without Git, GitHub's Code button, Download ZIP, gives the same files: unzip it and go into its
folder, `rfsnitch-main`. Every step below starts in that folder, the one with `requirements.txt` and
`spa.py`, which we call the `rfsnitch` folder.

### Install the Python packages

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

### A new chip: fuses and a bootloader

A new ATmega328P runs on its own clock inside, at 1 MHz, and has no bootloader, a small program kept
in the chip that loads new firmware through the serial port. So, once, an ISP (in-system
programming) programmer writes its fuses, settings kept in the chip apart from the program, such as
which clock it runs from, and a bootloader, optiboot. From then on the firmware goes in through the
serial adapter ("Load the firmware"). Ours is a USBasp [13]. Its 10-pin cable goes through a small
adapter to 6 pins into JP6, the ISP header, the right way round as "Build the board" says. The
USBasp powers the board through JP6, at 5 V on its original design, with its Power target jumper
closed [13]. Close it before you plug the USBasp in, or, on a USBasp with a jumper for 3.3 V and 5 V
in its place, set that one to 5 V. So if the serial adapter is on JP4, take its wires off first:
with both on the board, the USBasp's 5 V would reach the adapter.

![The USBasp on the ISP header, JP4 empty](docs/img/plain_isp.jpg)

The probes in the photo are left from other runs; this step does not need them.

On Windows the USBasp needs a USB driver: we use WinUSB, which Zadig [16] installs. Plug the USBasp
into the PC and open Zadig. Choose Options, List All Devices, and leave the other options as they
are. Pick USBasp in the list and check that its USB ID reads 16C0 05DC. Set the box to the right of
the green arrow to WinUSB, and click the big button: Install Driver when the USBasp has no driver,
Replace Driver when it has another one, or Reinstall Driver when it has WinUSB already, as ours had
(Upgrade Driver or Downgrade Driver when its WinUSB is another version). The small arrow on the
button opens other choices, open in the second screenshot below; you do not need them.

![Zadig's Options menu](docs/img/zadig_list_all.png)

![Zadig with the USBasp](docs/img/zadig_usbasp.png)

The bootloader is `optiboot_atmega328.hex` of the Arduino AVR core 1.8.8: open [19] and save the
file with GitHub's Download raw file button. If your browser puts it in your Downloads folder, move
it into the `rfsnitch` folder. Then check its SHA-256, a fingerprint of the file's bytes, which must
read `3fe5f1e25110ba20ca8ec7b520c1146417bcf864c80ebd960edeb16efa5b9a61`: in PowerShell,
`Get-FileHash optiboot_atmega328.hex` prints it with capital letters; on Linux,
`sha256sum optiboot_atmega328.hex`; on macOS, `shasum -a 256 optiboot_atmega328.hex`. If it differs,
save the file again with the Download raw file button. It is built for 16 MHz and 115200 baud (bits
a second), so on our 8 MHz crystal it talks at about 57600 baud, the speed of the avrdude commands
of "Load the firmware".

Run this part's commands from the `rfsnitch` folder. On Windows, take the Windows x64 zip from
avrdude's releases page (we used version 8.3), unzip it, and type the full path of its `avrdude.exe`
in place of `avrdude` below, or add its folder to PATH, the list of folders where Windows looks for
programs. In PowerShell a path with spaces needs quotes and `&` in front, as in
`& "C:\my tools\avrdude.exe" -c usbasp ...`. First, read the chip, to see that the USBasp reaches
it. Ours, on a new chip:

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

lfuse 0x62, hfuse 0xD9 and efuse 0xFF are the data sheet's defaults [8]. `-B 125` slows the
USBasp's clock for a chip that runs at 1 MHz. Ours has an older firmware that cannot change it,
which is what the `Error: cannot set sck period` line says, and it read the new chip anyway. If
yours prints that line and cannot read the chip, close its slow clock jumper: the original USBasp's
Readme calls it J3 and asks for it when the chip's clock is under 1.5 MHz [13]. If avrdude still
cannot reach the chip, check the plug on JP6 and the Power target jumper.

Then write the fuses and optiboot. **This erases the whole chip, and lfuse 0xFF runs it from the
crystal: fit the 8 MHz crystal and its two 22 pF capacitors first.** With this fuse and no crystal
the chip has no clock: it runs nothing, and the USBasp cannot reach it until a crystal is in place.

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
Writing | ################################################## | 100% 0.40s
Reading | ################################################## | 100% 0.27s
502 bytes of flash verified

Avrdude done.  Thank you.
```

lfuse 0xFF runs the chip from the crystal, hfuse 0xDE starts it in the bootloader, and efuse 0xFD
turns on the reset at low voltage of "The shunt's size" [8].

Now unplug the USBasp and take it off JP6. Many USBasps, ours too, power the board at 5 V; the
attacks run at 3.3 V, from the serial adapter, with the chip at 8 MHz from its crystal. So wire the
serial adapter to JP4 as "The serial adapter" says, and plug it in. Load firmware from now on
through it, as "Load the firmware" says, and skip the USBasp command there: it is for a chip with no
bootloader, and it writes hfuse 0xD9 and erases optiboot.

### The serial adapter

![The USB-serial adapter on the Notduino](docs/img/plain_uart.jpg)

Ours is a DSD TECH SH-U09C5, a USB-serial adapter with an FTDI chip that works at 5 V, 3.3 V, 2.5 V
or 1.8 V: a jumper inside its clear case picks the voltage, and it goes on the position marked 3V3.
Its 3.3 V output also powers the board, so the board needs no other supply. Before you wire it, plug
it into the PC and check with the multimeter that its VCC wire reads about 3.3 V against its GND
wire, then unplug it. With the adapter unplugged from the PC, four wires of its six-wire cable go to
JP4, the five-pin header marked GND, 3V3, TXD, RXD and RST, by the names printed on both: GND to GND
(pin 1), VCC to 3V3 (pin 2), TXD to RXD (pin 4) and RXD to TXD (pin 3). The 1 and 0 printed next to
TXD and RXD are not pin numbers: they are the Arduino numbers of the chip's pins PD1 and PD0. RTS
and CTS stay unconnected. Its DTR pin is on the header inside the case, under the window in its top:
the white wire in the photo below is on it, and it goes straight to RST, JP4 pin 5, with no
capacitor.

![Where the DTR wire comes from](docs/img/plain_dtr.jpg)

The pins inside the case are named on the back of the adapter's board:

![The names on the back of the adapter's board](docs/img/plain_dtr_back.jpg)

Seen from the side, the header has seven pairs of pins. The four pairs nearer the USB plug pick the
voltage, with the jumper on the third, 3V3. DTR# is on the sixth pair, the second from the cable's
end: the pin of that pair nearer the middle of the board, in front in the photo below. On the back,
too, DTR#'s hole is the one of its row nearer the middle of the board.

![The DTR wire seen from the side](docs/img/plain_dtr_side.jpg)

With no capacitor, the chip stays in reset for as long as DTR is on. avrdude 8.3, spa.py and cpa.py
switch DTR on and off to restart the chip, so they work with DTR wired straight; avrdude before 7.2
keeps DTR on while it works, and then the chip stays in reset. A 100 nF capacitor between DTR and
RST works too, as "The capacitor" says: then the chip restarts once each time DTR turns on. TX sends
and RX receives, so they cross. RESET restarts the chip, and spa.py and avrdude switch DTR to
restart it. With DTR wired straight, do not press the board's RST button while the adapter is
plugged in: the button would pull the adapter's DTR pin to GND.

### Load the firmware

The two builds are ready in [firmware/password/](firmware/password/), with the password `dr3gcl4`:
`password_8mhz.hex` for a chip at 3.3 V with an 8 MHz crystal, like ours, and `password_16mhz.hex`
for a 5 V board at 16 MHz, such as an Arduino UNO with a shunt added. We have run the 16 MHz build
at 16 MHz and 5 V ("At 16 MHz and 5 V, as on an Arduino UNO"); the steps here are for the Notduino
at 8 MHz. The builds also hold AVR-LibC's start-up and watchdog code, under its own license
([firmware/AVR-LibC-LICENSE.txt](firmware/AVR-LibC-LICENSE.txt)).

If the chip has optiboot, the bootloader of "A new chip" (an Arduino UNO comes with it), avrdude [15]
loads the firmware through the USB-serial adapter, which restarts the chip through DTR. On Windows,
type avrdude's full path, or add its folder to PATH, as "A new chip" says. COM5 is an example: put
your adapter's port in its place. To find it on Windows, open Device Manager, Ports (COM & LPT), and
unplug and plug in the adapter: the line that goes away and comes back is yours. On Linux it looks
like `/dev/ttyUSB0`, on macOS like `/dev/cu.usbserial-XXXX`. From the `rfsnitch` folder:

```
cd firmware\password
avrdude -c arduino -P COM5 -b 57600 -p m328p -D -U flash:w:password_8mhz.hex:i
cd ..\..
```

Ours ended like this:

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

On Linux and macOS the folders are `firmware/password` and `../..`. When it works, avrdude ends with
`454 bytes of flash verified` and `Avrdude done. Thank you.`. An
`Error: programmer is not responding` line and a `Warning: attempt 1 of 10: not in sync` line before
them do no harm. If it gives up after its 10 attempts, check the port and the wires, DTR's too; if
they are right, the chip may have no bootloader. On an Arduino UNO the line is
`avrdude -c arduino -P COM5 -b 115200 -p m328p -D -U flash:w:password_16mhz.hex:i`.

Without a bootloader, or to load the firmware with no serial adapter, use an ISP programmer such as
a USBasp [13], wired to the board's ISP header (JP6 on the Notduino) as its own guide says. The
USBasp's readme says that without a level converter it can program only 5 V boards, so let it power
the board at 5 V through JP6, as we did: on its original design, the Power target jumper does that.
Take the USB-serial adapter's wires off JP4 first, and put them back once the USBasp is off the
board: through those wires the USBasp's 5 V would reach the adapter. **This command writes the
chip's fuses and erases the whole flash, a bootloader too**: lfuse 0xFF runs the chip from its
crystal, so write it only with the crystal in place, and hfuse 0xD9 starts the chip at the firmware,
with no bootloader. From the `rfsnitch` folder:

```
cd firmware\password
avrdude -c usbasp -p m328p -B 125 -U efuse:w:0xFD:m -U hfuse:w:0xD9:m -U flash:w:password_8mhz.hex:i -U lfuse:w:0xFF:m
cd ..\..
```

If avrdude says it cannot set the SCK period, the USBasp has an older firmware: close its slow clock
jumper for a new chip.

To build them yourself you need avr-gcc 8 or newer and AVR-LibC [17]. In `firmware/password/`,
`make` writes both .hex files again, and `make PASSWORD=abc12` builds them with another password,
of 2 to 16 characters from `a` to `z` and `0` to `9`. Without make, run these four lines there,
with your password in place of `dr3gcl4`:

```
avr-gcc -mmcu=atmega328p -O2 -Wall -Wextra -std=gnu11 -DPASSWORD=dr3gcl4 -DF_CPU=8000000UL -o password_8mhz.elf password.c
avr-objcopy -O ihex -R .eeprom password_8mhz.elf password_8mhz.hex
avr-gcc -mmcu=atmega328p -O2 -Wall -Wextra -std=gnu11 -DPASSWORD=dr3gcl4 -DF_CPU=16000000UL -o password_16mhz.elf password.c
avr-objcopy -O ihex -R .eeprom password_16mhz.elf password_16mhz.hex
```

### Check the chip

The chip talks at 38400 baud, 8N1: 8 data bits, no parity bit and 1 stop bit. To check it, open the
port in a serial terminal, a program that shows what the chip sends and sends what you type.
pySerial, which the Python packages installed, has one, miniterm.

With DTR wired straight to RST, as ours is, miniterm is different from avrdude: it switches DTR on
when it opens the port, and then the chip stays in reset, silent, until the terminal closes. Give it
`--dtr 0`, which keeps DTR off:

```
venv\Scripts\python -m serial.tools.miniterm --dtr 0 COM5 38400
```

On Windows the chip does not restart then, so `password` does not show: type a password and press
Enter (nothing shows while you type), and it answers `OK` or `FAIL`. On Linux and macOS, opening the
port may restart it, and then `password` shows first. Ctrl+] closes miniterm, and so does closing
its window. If the chip stays silent, check that the adapter's TXD and RXD cross to the board's RXD
and TXD, that the port is the adapter's, that you gave `--dtr 0`, and that the build you loaded is
the one for your crystal. To check that the white wire is on DTR#, open miniterm once without
`--dtr 0` and type a password: the chip must stay silent, held in reset, and answer again once you
open it with `--dtr 0`. Close miniterm before you run avrdude, spa.py or cpa.py.

With a 100 nF capacitor in the DTR wire, open the port without `--dtr 0`:

```
venv\Scripts\python -m serial.tools.miniterm COM5 38400
```

Opening the port restarts the chip. About 2 s later it prints `password` and then `pw: `: until then
its bootloader reads what you type. Type a password and press Enter (nothing shows while you type),
and it answers `OK` or `FAIL`. Ctrl+] closes the terminal, and so does closing its window. Close it
before you run avrdude or spa.py: on Windows only one program at a time can open a serial port; on
Linux and macOS two can, and then each may get only part of what the chip sends.

### Let Python reach the oscilloscope

- spa.py and cpa.py set up the oscilloscope themselves, but leave two settings of its trigger menu
  alone: keep Coupling at DC and Noise Reject at Off. To see them, press Setup among the trigger
  buttons: they are in the menu along the bottom of the screen, as the screen in "Run the SPA
  yourself" shows.
- Over USB on Windows, the oscilloscope needs the WinUSB driver, in place of the driver that
  NI-VISA, National Instruments' software for instruments, would use; you do not need NI-VISA. Zadig
  [16] installs it. Pick the oscilloscope in its list by its USB ID, the two numbers a USB device
  gives for its maker and its model. spa.py and cpa.py look for F4EC or F4ED as the first one; ours
  reads F4ED EE3A, the 62701 and 60986 of the run in "Run the SPA yourself" written in hexadecimal.
  If it is not in the list, choose Options, List All Devices. Then pick WinUSB and click the big
  button, as for the USBasp ("A new chip"). Never pick another device, such as the keyboard or the
  USB-serial adapter: WinUSB would replace that device's driver too, and the device would stop
  working until you put its driver back in Device Manager.

  ![Zadig with the oscilloscope](docs/img/zadig_siglent.png)
- Over USB on Linux, a udev rule (a file that tells Linux who may open a device) lets a normal user
  open it, and the dialout group the serial port; spa.py and cpa.py print both when they need them.
- Over the LAN, give its address, for example `--scope 192.168.1.50` to spa.py and cpa.py and
  `--lan 192.168.1.50` to findscope.py, or put it in the `RFSNITCH_SCOPE_LAN` environment variable
  (in PowerShell, `$env:RFSNITCH_SCOPE_LAN = "192.168.1.50"`). The PC and the oscilloscope must be
  on the same network: plug the oscilloscope's LAN port into it, and read the oscilloscope's address
  in its LAN settings.

`venv\Scripts\python findscope.py` says which oscilloscope it found and how, in its last line, like
`scope: Siglent Technologies SDS1202X-E over USB (USB0::62701::60986::<serial number>::0::INSTR)`.
When it finds none, its message ends with what to check.

### The probes

The photo at the start of this part shows the probes on. The drawing shows the same from above, with
the board a quarter turn to the left of the photo: JP4 at the top left, the SMA connectors at the
bottom.

![Where each probe and wire goes, drawn](docs/img/setup_standard.png)

Put the probes on with the board off: unplug the serial adapter from the PC first, as "Good habits"
says. Each probe's ground clip is joined to the oscilloscope's ground, so put it only on a GND point
("The oscilloscope's ground" says why).

Switch a passive probe to 10X and plug it into channel 1. Keep it at 10X: at 1X our probe, a Siglent
PP215, passes only up to 6 MHz [20], and the chip's signal through it fell to a quarter or less
("Less noise: a ground spring or a coax cable"). Put no 50 Ω terminator on channel 1: a passive
probe is made for the oscilloscope's own input. If you have never used the probe, compensate it
first, as the oscilloscope's manual says [10]: put its ground clip on the ground terminal under the
probe compensation output and its tip on that output, press Auto Setup, and turn the screw in the
small hole on the probe with a plastic screwdriver until the wave's corners are square, neither
rounded nor peaked. Then put its ground clip on the GND test point next to the RST button, and its
tip on the T.VCC test point, the chip's end of R1. Hook it low on the loop, as close to the board as
it goes (on ours, next to its white base), as in the photo. A ground spring in place of the clip, or
a coax cable in place of the probe, picks up much less radio ("Less noise: a ground spring or a coax
cable").

Channel 1 runs in AC coupling, which puts a capacitor in the oscilloscope's input: the steady
3.07 V stays out, and only the changes come through, at 0.1 V a division. spa.py and cpa.py set this
up when you add `--probe`: channel 1 in AC coupling, the probe at 10X and 0.1 V a division. They
tell the oscilloscope that the probe is at 10X, so that the screen shows the voltage at its tip;
they cannot move the switch on the probe. This is channel 1's coupling; the trigger menu's Coupling
stays at DC, as "Let Python reach the oscilloscope" says.

Check that the probe's hook holds the metal of the test point. Twice ours did not: once it moved in
the middle of a run, and once after we had soldered next to it, until we cleaned the test point.
Both times the signal fell to less than half at once, with the same shape, and came back once the
hook held the metal again. A sign of it before a run: the first `auto offset` line shows a much
narrower range. On our board that line read -0.084 to +0.040 V with the hook low on T.VCC's loop
("Run the SPA yourself"). On another board of ours, with no LED blinking, it read -0.096 to +0.056 V
with the hook on the metal, and -0.056 to +0.028 V the time we had soldered next to it ("A second
board, with only C1 on its supply").

Switch the second probe to 1X and plug it into the EXT input: at 1X the EXT input sees the trigger
pulse at its full height, about 3 V, far above the 0.15 V at which spa.py and cpa.py trigger. Put
its ground clip on the same GND test point as the first probe's, and its tip on the T.TRIG test
point, which is the chip's pin PC0. The pin marked 0 on JP3, next to T.TRIG (to its right in the
drawing, below it in the photo), carries the same signal: if your board has no loop soldered at
T.TRIG, hook the probe there.

Then plug the serial adapter back into the PC and check T.VCC with the firmware running, with a
multimeter on DC volts, its black lead on the GND test point and its red lead on T.VCC's loop, or on
the oscilloscope. On the oscilloscope, press Auto among the trigger buttons, so that the screen runs
although the chip sends no trigger while it waits; spa.py and cpa.py set the trigger again when they
start. Then press the channel 1 button, set Coupling to DC and Probe to 10X (at its default, 1X, the
screen shows a tenth of the voltage), turn the scale to 1 V a division, press Measure, then Type,
turn the knob to Mean and push it. It should read 3.0 V or more: the chip can reset itself when its
supply drops below 2.5 V to 2.9 V. If yours reads less, check that the adapter is set to 3.3 V, and
if it is, take R5 out and solder a short wire into its two holes. Our runs had R5 in place, with
T.VCC at about 3.07 V.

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
the black bar is 125 ns, one tick at 8 MHz. More current pulls T.VCC down, so each burst shows as a
dip. The two deeper dips at 0 µs and 2.25 µs come with the edges of the trigger pulse, the trigger
pin switching, not the check: they show at every point we probed, even with the probe's tip on GND
("What the probe sees", "Along the supply"). From its lowest to its highest this capture spans 96 mV
at the probe tip; the 10X probe divides that by 10, so the oscilloscope's input sees about 10 mV.

### The trigger

The oscilloscope has to know when to record. Our firmware raises its pin PC0 for 2.25 µs (18 ticks
at 8 MHz) just before it checks the password, the yellow band above. The probe takes that pin to the
oscilloscope's EXT input, and the oscilloscope starts each capture on the rising edge. So time 0 is
almost the same point of the program in every capture, and we can compare captures sample by
sample ("Lining up the captures" deals with the "almost"). The oscilloscope also keeps the 4 µs
before the edge.

The pulse always has the same length, whatever you type, so it tells nothing by itself.

### Noise, and why we average

A real bench is noisy, and no two captures of the same attempt come out alike:

![Noise: one capture, the average of 64, and what is left](docs/img/probe_spa_2_noise.png)

At the top is one of 64 captures of the attempt "0", the median one by its noise: sorted by how
noisy they are, one of the two in the middle. In the middle of the figure, the average of all 64; at
the bottom, the top one minus the average: the noise alone.

To average captures, we add them sample by sample and divide by how many there are. The chip's
pattern is the same in every capture, so it stays as it is. The noise goes up in some captures and
down in others at the same moment, so most of it cancels out: random noise added up 64 times grows
only about √64 = 8 times, so the average keeps an eighth of it. We measure the noise as rms (root
mean square), a kind of average size of the wiggles: square each sample of the noise, average the
squares, and take the square root. Each of these captures was 3.2 mV to 5.5 mV rms away from the
average, 3.45 mV the median one, and the noise left in the average of the 64 was about 0.5 mV rms.
spa.py calls the number of captures it averages for each attempt M.

Most of this noise is faster than the chip's work. From 80 MHz to 110 MHz, around the band of FM
radio, the 64 captures carried a median of 2.3 mV rms, against 3.45 mV in all: radio stations ("What
the probe sees" looks closer).

### The filter

The chip's bursts come 8 million times a second, one every 125 ns, with faster wiggles inside each
burst. The radio is far faster, and a slow wander of the supply would be far slower, so filters can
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
once a tick, 8 MHz, keeps 86 % of its size, but the faster wiggles inside each burst go, so the
bursts come out smaller.

![The filters on the noise of one capture](docs/img/probe_spa_3_filter.png)

On our board the high-pass filter takes little away: the capacitors hold the supply's end of R1
still ("The board"), and the typical capture carried only 0.8 mV rms below 0.5 MHz. Where an LED
blinks on the supply, as in a later part, it takes the LED's slow steps away ("Noise on purpose: the
LED"). The low-pass filter takes most of the rest: the typical capture was 3.35 mV rms away from the
average after the high-pass filter, and 0.85 mV after both. It also makes the chip's bursts smaller:
from 2.6 µs to 8 µs the average of the 64 spans 76 mV after the high-pass filter, and 54 mV after
both.

The lessons add `--low-pass` to every spa.py and cpa.py command, for the FM radio in the probe's
captures, whose band runs from 87.5 MHz to 108 MHz in most countries ("What the probe sees"). On our
board, in four runs in a row, spa.py needed 259 captures with it each time, the fewest it takes, and
555 and 407 without it ("Run the SPA yourself"). On another of our boards, with C2 to C7 left out
and a 10 Ω shunt, through a coax cable from its SMA connector, it saved no captures at 8 MHz ("A
bigger shunt: more signal, and more noise"). Where the rest of this README speaks of spa.py's or
cpa.py's filter, it means the high-pass filter.

### Lining up the captures

The oscilloscope takes a sample every 2 ns, on its own clock. The trigger edge comes from the chip,
so it can fall anywhere between two samples, and the chip's ticks fall at a slightly different place
among the samples in every capture. In 64 captures of the same attempt, the shifts spread over 3.4
ns, with a standard deviation of 0.8 ns. A standard deviation tells how much numbers spread around
their average. On a steep edge of the trace, even a shift of 1 ns changes the value of a sample a
lot, so captures that are not lined up blur their average.

![The same edge in 16 captures](docs/img/probe_spa_4_align.png)

On the left, the same edge in 16 captures, as they came: they do not fall on top of each other.
spa.py lines up every capture with the first one; its output calls this the alignment. It uses the 2
µs right after the trigger, where the chip runs the same instructions in every attempt. It slides
the capture one sample at a time, up to 8 samples each way, keeps the shift where it matches the
first capture best over those 2 µs, and refines that shift to a fraction of a sample. Then it slides
the capture back, working out the values between two samples by drawing a straight line between
them. On the right, the same 16 captures after that. The median is the middle value once the numbers
are sorted (with an even count, halfway between the two in the middle). Lined up, the median capture
was 3.0 mV rms away from the average instead of 3.45 mV.

A ChipWhisperer can take its samples in step with the target's clock. NewAE calls this capture
synchronous to the target's clock, and says it helps attacks succeed at much lower sampling
frequencies than a conventional oscilloscope [21]. With an ordinary oscilloscope, we line the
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
If the first character is wrong, it stops at once. If it is right, the loop goes round once more to
look at the second one. Each round takes 10 ticks over its instructions, the steps of the program:
two loads of 2 ticks each, which fetch a byte from memory into a register, a compare that skips one
instruction (2 ticks), an add (`subi r24, 0xFF`, which subtracts 255: in a byte that is the same as
adding 1) and a compare (1 tick each), and the jump back (2 ticks). The tick counts come from the
datasheet's instruction set summary [8], and the instructions from the firmware itself:
`avr-objdump -D -m avr5 password_8mhz.hex` lists them. At 8 MHz, 10 ticks are 1.25 µs.

All the times in this lesson are for the 8 MHz build in this repository, made with avr-gcc
14.3.0. The 16 MHz build has a 34-tick pulse (2.125 µs), its right and wrong attempts move apart at
2.75 µs, and each right character adds 0.625 µs.

`sizeof(password)` counts the zero that ends the text too, so the loop also checks that the attempt
ends where the password does: only the whole password gets `OK`. The password is `dr3gcl4`. The
attack does not know it.

### A wrong and a right first character

![A wrong and the right first character](docs/img/probe_spa_5_two_attempts.png)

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

![Each candidate minus the reference](docs/img/probe_spa_6_subtract.png)

The 35 wrong candidates stop where the reference stops, so their difference stays near zero,
with small bumps from the data. The right one, "d", does not.

### A score for each candidate

To let the computer choose, we give each candidate a score: how far its difference from the
reference goes from zero, up or down, added up over 8 µs. The difference of "d" lasts about 6 µs,
from 3.5 µs to about 9 µs in the figure above; after that, the two traces look the same again, and
more samples would add only noise. For the first character the attack does not know yet where the
difference starts, so spa.py adds up the 8 µs after the trigger, which hold most of it:

![The score of each candidate, first character](docs/img/probe_spa_7_scores_first.png)

"d" scores 11.2 times the average wrong candidate: the figure divides each score by that average, so
11.2 is a ratio. To decide, spa.py takes the scores of the other 35 candidates, their average and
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

![The score of each candidate, second character](docs/img/probe_spa_8_scores_second.png)

"dr" wins, at 11.4 times the average wrong one. We go on like this, one position at a time.

### Each right character shows up later

![Each right character](docs/img/probe_spa_9_each_character.png)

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
the time of the answer can leak the password too, as in Kocher's timing attacks [5]. This lesson
looks only at the power.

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
auto offset, probe at +0 V: -0.084 to +0.040 V (-0.068 to +0.036 V at 0.05 and 99.95 %), the larger peaks negative, 1.9 times the others
auto offset: +0.02 V, the window -0.520 to +0.476 V
position 0: 'd' at 21.9 sigma, M = 1, 6 s
position 1: 'r' at 27.8 sigma, M = 1, 5 s
position 2: '3' at 10.7 sigma, M = 1, 6 s
position 3: 'g' at 32.6 sigma, M = 1, 5 s
position 4: 'c' at 22.6 sigma, M = 1, 5 s
position 5: 'l' at 23.6 sigma, M = 1, 5 s
position 6: '4' at 30.3 sigma, M = 1, 5 s
password: dr3gcl4
259 captures in 39 s
alignment: the captures moved up to 3.60 ns, with a standard deviation of 1.15 ns
```

The two `auto offset` lines come first: spa.py takes a few captures, sees how far the signal goes up
and down, and moves the oscilloscope's offset so that the signal sits in the middle of what it can
record, whichever way the signal points. Then comes one line for each position of the password,
counted from 0: position 0 is the first character. M is the number of captures averaged for each
attempt, and sigma counts the standard deviations by which the winner stands above the others. The
259 captures are 7 positions of 37 attempts each, the reference and the 36 candidates.

In the `auto offset` lines, "probe" means the few trial captures that spa.py takes first, not the
10X probe, and "the larger peaks negative, 1.9 times the others" means that the trial captures reach
1.9 times further below their middle than above it. The range in brackets leaves out the 0.05 %
lowest and the 0.05 % highest samples. A position line under 5 sigma, followed by
`no character stands out`, is only the leader so far, and spa.py doubles M for that position and the
ones after it.

We ran spa.py four times in a row on that bench: with `--low-pass`, without it twice, then with it
again, so that a change that builds up slowly on the bench would affect the runs with and without it
alike. With the option every position passed at M = 1, at 7.5 to 32.6 sigma: 259 captures in 39 s
and in 38 s. Without it, in each run one position fell short at M = 1, and spa.py went on at M = 2:
555 captures in 79 s and 407 in 58 s.

When the run ends, the oscilloscope shows the last capture, with the settings spa.py gave it:

![The oscilloscope's screen after a run of spa.py](docs/img/screen_spa_probe.png)

At the top, 2 µs a division; at the top right, 500 MSa/s and 14.0 kpts, 14,000 points. On the right,
the trigger on EXT, on a rising edge, at 150 mV, and channel 1 in AC coupling at 1 MΩ, at 10X, 100
mV a division and an offset of 20 mV. The menu along the bottom is the trigger menu: Coupling at DC
and Noise Reject at Off, the two settings that "Let Python reach the oscilloscope" asks you to leave
as they are.

If it does not work:

- Ctrl+C stops a run after the capture in progress.
- If the `auto offset` line ends with a warning that the traces span only a few codes, check that
  the probe's hook holds the metal of T.VCC ("The probes").
- If spa.py's output mentions `a larger volts per division`, the signal went past the edge of the
  oscilloscope's window or came close to it ("The oscilloscope records a window of voltages"). Add
  `--volts-per-div 0.2`, one step above the 0.1 that `--probe` sets. Use the option, not the
  oscilloscope's scale knob: spa.py sets the scale itself. cpa.py warns the same way and takes the
  same option.
- If spa.py says there is no trigger, check the probe on PC0 and on EXT.
- If M keeps doubling, check that you gave `--low-pass`: without it, M went to 2 in our runs above,
  and to 16 on an earlier day ("What the probe sees"). If it keeps doubling with `--low-pass` too,
  check that the probe's hook holds the metal of the test point ("The probes").

spa.py does all the steps above:

1. It finds the oscilloscope, resets the chip and waits for its `password` line.
2. It sets up the oscilloscope: with `--probe`, channel 1 in AC coupling, the probe at 10X and 0.1 V
   per division, with its 20 MHz bandwidth limit on, 14,000 samples at 500 MSa/s from 4 µs before
   the trigger to 24 µs after it, and the trigger on EXT, rising, at 0.15 V. It centers the offset
   on a few captures of the target.
3. For each position it captures the reference and the 36 candidates, M times each (M is 1 to start
   with). It lines up each capture, averages the M captures of each attempt, filters the average and
   gives each candidate its score over 8 µs.
4. It keeps the winner when it stands more than 5 standard deviations above the others; if not, it
   doubles M and tries the position again.
5. It stops when the chip answers `OK`.

`--averages M` starts with more captures per attempt. `--raw` leaves out the alignment and the
high-pass filter, and `--low-pass` adds the low-pass filter; both filters are in "The filter", and
spa.py stops with a message if you give `--raw` and `--low-pass` together. `--save FILE` keeps the
averaged traces of each position, as spa.py scored them, in a new NumPy file.
`venv\Scripts\python spa.py --help` lists the others.

## CPA: an AES key from many power traces

Eric Brier, Christophe Clavier and Francis Olivier described CPA in 2004 [7], and compared it with
the DPA of Kocher, Jaffe and Jun [6]. In the SPA lesson the path of the code gave the password away.
Our AES code encrypts with the same instructions whatever the key and the message, the plaintext, so
its path gives nothing away. What the key changes is the data the chip moves, and the data changes
the chip's current a little: too little to read in one capture. So we capture the chip encrypting
many random messages, and let statistics find the key. Each message is different on purpose: the
attack looks for the current going up and down with the data, and with the same message every time
the data would never change.

In this lesson the chip encrypts with AES-128 and a key that the attack does not know, and we find
all 16 bytes of the key, one byte at a time.

### AES in a few lines

AES-128 [22] turns a 16-byte message, the plaintext, into a 16-byte ciphertext, with a 16-byte key.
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

Its S-box is the standard's table, its steps follow sections 5.1 and 5.2 of the standard [22], and
it computes MixColumns the way the AES proposal shows for 8-bit processors [23]. We checked it
against NIST's 284 known answer tests for AES-128 [24], inputs whose right outputs NIST publishes,
the example in Appendix B of the standard, and 100,000 random keys and plaintexts against another
AES library, PyCryptodome [25]: every answer was right. We also ran the .hex files in a cycle
simulator, a program that executes the chip's instructions and counts every tick: 200 random
plaintexts each, every ciphertext right, and every encryption of the 8 MHz build took the same
5,648 ticks from the trigger to the first byte of the answer.

The key built into the firmware is `dr3gcl4-40c3-key`: 16 characters, so 16 bytes. The attack does
not know it.

### One capture of the encryption

![One capture of the encryption](docs/img/probe_cpa_1_one_capture.png)

The oscilloscope records 70 µs, from 5 µs before the trigger to 65 µs after it: 17,500 samples, one
every 4 ns. The whole encryption takes about 0.7 ms, but the attack only needs its start. The cycle
simulator tells when each step runs: AddRoundKey reads the 16 key bytes from 7.75 µs to 28.6 µs, and
SubBytes looks up the 16 bytes from 31 µs to 43.25 µs, one byte after another. The lower panel shows
the lookups of bytes 0 to 5. The capture is drawn as cpa.py uses it with `--low-pass`: lined up with
the first one and through both filters.

One capture does not show which value the chip looked up. We need many captures, and a way to
compare them with our guesses.

### The power follows the data

Inside the chip, each bit travels as the voltage on a tiny wire, and changing that voltage takes a
little current. In the simplest model, each 1 bit the chip moves takes a little more current than a
0, so the current follows the number of 1 bits in a byte, its Hamming weight: 0 for 0x00, 4 for 0x0F
and 8 for 0xFF. Brier et al. count the bits that change from an earlier value, the Hamming distance;
counting the 1 bits is the case where that earlier value is 0 [7]. Our attack counts the 1 bits,
and the figure below shows that this works on our chip.

![The power follows the data](docs/img/probe_cpa_2_power_follows_data.png)

Here we cheat once, to show the idea. We know the key, so for each of 3,000 captures we work out
byte 0's S-box result and count its 1 bits. Each dot is one capture: its count of 1 bits, and the
value of its trace at 31.54 µs, where the right guess correlates most, about four ticks after the
chip looks up byte 0. The red line joins the average of each column: each 1 bit makes the dip about
1.5 mV deeper. More current pulls T.VCC down, so more 1 bits make a deeper dip. Most captures land
in the middle columns: of the 256 values of a byte, 70 have four 1 bits, and only one has none.

Around the average of their column, the dots spread with a standard deviation of 2.2 mV: the noise
is bigger than the difference one bit makes. That is why one capture cannot tell you the bits. Many
captures can: each red dot is the average of one column, and in an average the noise cancels out, as
in the SPA lesson (see "Noise, and why we average"), while the step of about 1.5 mV for each bit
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
have nothing to do with each other. Brier et al. call it the correlation factor [7]; it is better
known as Pearson's correlation coefficient. The attack has no simulator, so it does not know when
the chip handles byte 0: cpa.py works out r at every one of the 17,500 samples, for each of the 256
guesses.

![The correlation of each guess](docs/img/probe_cpa_3_correlation.png)

The right guess, 0x64 (the letter "d"), reaches -0.69 at 31.54 µs. It is negative because more
current pulls T.VCC down, so more 1 bits make a deeper dip. Near 50 µs, while MixColumns works on
the column of four bytes that holds byte 0, it swings from -0.63 to +0.38. The sign changes from one
moment to the next, so cpa.py looks at the size of the correlation, |r|; that way it also works
whichever way the signal points.

The 255 wrong guesses (gray) stay within about 0.2 of zero. Part of that comes by chance: with 3,000
captures and 17,500 samples, a wrong guess finds a little correlation somewhere. With fewer captures
chance gives more: with the 300 traces of the run in "Run the CPA yourself", the best wrong guess of
byte 0 reached 0.30. Part comes from other values the chip handles. Near 8 µs, where the chip XORs
the plaintext byte with the key byte, the predictions of some wrong guesses resemble that XOR a
little. Near 31 µs and 50 µs, where the right guess peaks, they resemble the right predictions a
little (see "Why after the S-box").

### The right guess stands out

![The largest |r| of each guess](docs/img/probe_cpa_4_guesses.png)

For each guess cpa.py keeps the largest |r| anywhere in the capture, and picks the guess with the
largest of all. For byte 0 that is 0x64, at 0.69; the best wrong guess, 0xa5, reaches 0.20.

### Why after the S-box

The XOR before the S-box leaks even more: the 1 bits of plaintext[0] XOR key[0] reach |r| = 0.925 at
8.54 µs. But for that value the guess with every bit flipped, 0x9b, predicts exactly 8 minus the
right count, so its |r| is exactly the same, 0.925, and the attack cannot tell the two apart. A
guess one bit away from the right one predicts counts that differ by just 1, and reaches 0.63 to
0.72. The S-box scrambles its input: flip one bit of the input and, on average, about 4 of the 8
bits of the output change. So the predictions of a wrong guess hardly resemble the right ones: for
any key, their correlation with the right ones is between -0.23 and +0.19.

### Every byte has its moment

cpa.py does the same for each of the 16 key bytes: plaintext byte 1 for key byte 1, and so on.

![Each byte leaks when the chip works on it](docs/img/probe_cpa_5_each_byte.png)

Each row is the correlation of the right guess of one byte. Each row has its own vertical scale, so
that its peak fills the row: the number next to it is its real peak, from 0.30 for byte 1 to 0.82
for byte 12, so the heights of the rows cannot be compared. The marks come from the cycle simulator:
when the chip looks up the byte in the S-box, when it stores the result in memory, and when
MixColumns reads it again. Bytes 0, 4, 8 and 12 stay where they are in ShiftRows, so the chip stores
them right after the lookup. It keeps the others in its registers until it stores them in their new
places, from 43.5 µs to 46.25 µs. Six bytes peak within 0.3 µs after a mark. The others peak later,
up to 6.5 µs after their last mark: the simulator marks only the loads and stores, and the chip also
uses the values inside its registers. cpa.py takes whichever moment leaks most. That is why the
capture goes on to 65 µs: cut at 44 µs, right after the lookups, the same captures gave no key, even
all 3,000 of them, with five bytes still wrong.

Byte 1 leaks least: with all 3,000 captures, its right guess reaches 0.30, and the best wrong guess
0.20.

### How many captures

On our board, with cpa.py's alignment and both filters, the whole key took from 150 to 700 captures,
a few hundred most of the time, depending on luck and on the noise. After every 50 new captures,
cpa.py runs the attack on all the captures so far. It stops as soon as the key it found encrypts the
first plaintext to the ciphertext the chip answered: if that works, the key is right, and nobody had
to know it in advance.

![How many captures it takes](docs/img/probe_cpa_6_how_many.png)

How many captures the attack needs depends on luck, on which captures come first. So we took two
sets of 3,000 captures and ran cpa.py's attack on each set 20 times, each time with the captures in
a new random order, lined up and filtered as cpa.py does, with `--low-pass` and without it. Each
line of the figure is the average, over the 20 orders, of how many key bytes were right: it reaches
16 only when every order has the whole key. Most bytes come out quickly: with 100 captures, on
average 11.5 of the 16 were right with `--low-pass`, and 9.3 without it.

With `--low-pass`, cpa.py needed a median of 275 captures for the whole key in the first set, from
200 to 450 depending on the order, and 300 in the second, from 150 to 700. Without it, the medians
were 300 and 350, from 200 to 400 and from 200 to 750. The 20 orders shuffle the same 3,000
captures, so they share that set's noise: a new run brings new noise and can need more, as one run
through our pickup did ("The CPA through the pickup"). The run of "Run the CPA yourself", with
`--low-pass`, found the key with 300 traces.

### The place of the right guess

To follow an attack while the captures add up, sort the 256 guesses of a key byte by their largest
|r|, from the largest down, and find the place of the right one, counted from 0: the number of
guesses ahead of it. That place is the partial guessing entropy, PGE, partial because it looks at
one byte, a part of the key; we count it as ChipWhisperer's analyzer does [4]. Its name comes from
the guessing entropy, which J. L. Massey defined in 1994 [26] and Standaert, Malkin and Yung use to
rate side-channel attacks: the average number of key candidates still to try after an attack [27].
A PGE of 0 means the guess with the largest |r| is the right one, and that is when a byte counts as
right in the figure above. Only someone who knows the key can work it out, so it is for studying an
attack: cpa.py does not know the key, and checks the whole key with a plaintext and its ciphertext
instead.

![The place of the right guess](docs/img/probe_cpa_7_pge.png)

The figure follows the 16 key bytes in the first set, with the captures in the order they were
taken, with `--low-pass` on the left and without it on the right. We worked the places out every 10
captures up to 100, every 25 up to 200 and every 50 up to 1,000. With 10 captures the right guesses
are anywhere in the list: their places average 111 with `--low-pass` and 123 without it, a little
below the 127.5 that random guesses would average (halfway between places 0 and 255). With few
captures a place jumps around by chance, then the places fall. With `--low-pass`, byte 1 is the
slowest: it reaches 0 at 150 captures, slips back to place 3 at 175 and place 2 at 200, and is at 0
from 250 on. Without it, bytes 1, 2 and 13 are the last, all at 0 from 300 on.

### Run the CPA yourself

With the bench of "With only an oscilloscope", load the AES firmware, then run cpa.py.

#### Load the AES firmware

The two builds are ready in [firmware/aes/](firmware/aes/), with the key `dr3gcl4-40c3-key`:
`aes_8mhz.hex` and `aes_16mhz.hex`, for the same boards as the password builds. As with the password
firmware, they also hold AVR-LibC's start-up and watchdog code, under its own license. With
optiboot, from the `rfsnitch` folder:

```
cd firmware\aes
avrdude -c arduino -P COM5 -b 57600 -p m328p -D -U flash:w:aes_8mhz.hex:i
cd ..\..
```

On Linux and macOS the folders are `firmware/aes` and `../..`. When it works, avrdude ends with
`2260 bytes of flash verified` and `Avrdude done. Thank you.`. On an Arduino UNO, load
`aes_16mhz.hex` at 115200 instead. We have run that build at 16 MHz and 5 V. Without a bootloader,
use the USBasp as "Load the firmware" says, from `firmware\aes` and with `aes_8mhz.hex` in place of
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

The chip talks at 38400 baud, 8N1. Check it as in "Check the chip". With DTR wired straight, open
miniterm with `--dtr 0`: nothing shows at first; type 32 hexadecimal digits and press Enter (nothing
shows while you type), and it answers the ciphertext, then `pt: `. On Linux and macOS, opening the
port may restart the chip, and then `aes` and `pt: ` show first. With a 100 nF capacitor on DTR, the
chip prints `aes` and then `pt: ` when the port opens; wait for `pt: `. With the key above, 32 zeros
give `b55522f3dd5d9d20324cd8b80f508af8`. Close miniterm before you run cpa.py.

#### Run the attack

On an earlier day, without `--low-pass`, the default of 1,000 traces was not enough on our board
("What the probe sees"), so give cpa.py more. From the `rfsnitch` folder:

```
venv\Scripts\python cpa.py --port COM5 --probe --low-pass --traces 10000 --every 100
```

`--every 100` runs the attack every 100 traces in place of 50: each attack takes all the traces so
far, so fewer attacks save time, and the run prints half the lines. If the key has not checked out
at 10,000 traces, cpa.py stops and says so. We have not timed a run that goes to 10,000 traces, and
with `--low-pass` ours stopped far earlier. Near the end it needs about 2 GB of memory: each trace
is 17,500 samples of 4 bytes, so 10,000 of them take 0.7 GB, and cpa.py holds three copies of them
during each attack. A real run on our board, the bench of the photo at the start of "With only an
oscilloscope". cpa.py calls each capture a trace:

```
scope: Siglent Technologies SDS1202X-E over USB (USB0::62701::60986::<serial number>::0::INSTR)
auto offset, probe at +0 V: -0.104 to +0.040 V (-0.088 to +0.028 V at 0.05 and 99.95 %), the larger peaks negative, 1.9 times the others
auto offset: +0.02 V, the window -0.520 to +0.476 V
100 traces: 6472e867636c302d340763332d6b6579 does not check out, 16 s
200 traces: 64723367636c342d341463332d6b6579 does not check out, 33 s
300 traces: 64723367636c342d343063332d6b6579 checks out, 49 s
byte  guess  peak |r|  best wrong  at (us)
   0     64     0.756       0.302    31.54
   1     72     0.403       0.294    37.78
   2     33     0.306       0.275    64.67
   3     67     0.478       0.296    56.41
   4     63     0.632       0.307    34.78
   5     6c     0.457       0.275    49.92
   6     34     0.369       0.299    49.67
   7     2d     0.459       0.268    47.16
   8     34     0.643       0.290    38.04
   9     30     0.371       0.306    58.05
  10     63     0.766       0.312    51.54
  11     33     0.543       0.301    47.03
  12     2d     0.783       0.285    41.29
  13     6b     0.450       0.302    44.17
  14     65     0.706       0.288    59.68
  15     79     0.742       0.303    46.54
key: 64723367636c342d343063332d6b6579
key as text: dr3gcl4-40c3-key
found with 300 traces in 49 s
alignment: the captures moved up to 5.72 ns, with a standard deviation of 2.41 ns
```

Each line that starts with a number of traces is one attack: the key it found, and whether that key
encrypts the first plaintext to the ciphertext the chip sent. The table gives, for each byte of the
key, the guess, its largest |r|, the largest |r| of the 255 wrong guesses, and when the peak came.
With 300 traces, chance gives the wrong guesses more correlation than with 3,000: the best wrong
guess of each byte reached 0.27 to 0.31 here. The key bytes are the characters of
`dr3gcl4-40c3-key`: 0x64 is "d", 0x72 is "r", and so on. Each key in the attack lines is 16 pairs of
hexadecimal digits, byte 0 first.

If it does not work, check the same things as for spa.py ("Run the SPA yourself"): the hook on the
metal of T.VCC, `--low-pass`, and the warning of `a larger volts per division`, which cpa.py gives
too.

cpa.py does all the steps above:

1. It finds the oscilloscope, resets the chip and waits for its `aes` line.
2. It sets up the oscilloscope: with `--probe`, channel 1 in AC coupling, the probe at 10X and 0.1 V
   per division, 20 MHz bandwidth limit, 5 µs per division and 14,000 points. The SDS1202X-E then
   samples at 250 MSa/s over its 14 divisions, 70 µs, which makes 17,500 samples, from 5 µs before
   the trigger to 65 µs after it. The trigger is on EXT, rising, at 0.15 V. It centers the offset on
   a few captures of the target.
3. It sends a new random plaintext for each capture, and keeps the trace with its plaintext and the
   chip's ciphertext. It lines up each capture with the first one and filters it, with the low-pass
   filter too when `--low-pass` asks for it.
4. Every 50 captures, or every N with `--every N`, it runs the attack on all the captures so far,
   and stops as soon as the key checks out, or at 1,000 captures, or at N with `--traces N`.

`--traces N` uses at most N traces, and `--every N` runs the attack every N traces. `--raw` leaves
out the alignment and the high-pass filter, and `--low-pass` adds the low-pass filter; both filters
are in "The filter" in the SPA lesson, and cpa.py stops with a message if you give `--raw` and
`--low-pass` together. `--save FILE` keeps the traces as cpa.py attacked them in a new NumPy file.
`--load FILE` runs the attack again on such a file, with no oscilloscope or chip; it refuses
`--low-pass`, since the file holds its traces filtered as in their own run. Ctrl+C stops a run
after the capture in progress. `venv\Scripts\python cpa.py --help` lists the others.

## Experiments with the probe

The lessons ran on the kit as NewAE ships it, with the probe's long ground clip. This part tries
other days, points, boards and probes, and looks at what the captures show. Most of its runs use the
password firmware: load it back as "Load the firmware" says. A second Notduino, an LED with a Bus
Pirate 6, and the probe's ground spring or a coax cable are only for the sections that name them.
The Bus Pirate 6 [28] is a USB tool whose pins you set by typing commands in a serial terminal; here
one of its pins blinks the LED.

From here on our Notduinos go by number. Our first board is the board of the lessons. Our second
board has R1 of 51 Ω too, but C2 to C7 left out, so only C1 sits on its supply after R5 ("A second
board, with only C1 on its supply"). Our third board has C2 to C7 left out too, and receptacles at
R1, where our pickup or a plug-in shunt goes ("The pickup: a transformer and an amplifier"). One
more Notduino of ours, with a 10 Ω shunt at R1, carries an earlier pickup soldered across it ("Our
pickup").

### What the probe sees

On an earlier day our first board ran spa.py through the probe without `--low-pass`, and found the
password at M = 16:

```
scope: Siglent Technologies SDS1202X-E over USB (USB0::62701::60986::<serial number>::0::INSTR)
auto offset, probe at +0 V: -0.156 to +0.124 V (-0.112 to +0.100 V at 0.05 and 99.95 %), the larger peaks negative, 1.2 times the others
auto offset: +0 V, the window -0.500 to +0.496 V
position 0: 'm' at 3.5 sigma, M = 1, 5 s
no character stands out at position 0: again with M = 2, 74 captures, about 11 s
position 0: 'c' at 2.1 sigma, M = 2, 11 s
no character stands out at position 0: again with M = 4, 148 captures, about 21 s
position 0: 'm' at 3.0 sigma, M = 4, 21 s
no character stands out at position 0: again with M = 8, 296 captures, about 42 s
position 0: 'd' at 3.8 sigma, M = 8, 42 s
no character stands out at position 0: again with M = 16, 592 captures, about 84 s
position 0: 'd' at 7.5 sigma, M = 16, 84 s
position 1: 'r' at 10.6 sigma, M = 16, 84 s
position 2: '3' at 9.4 sigma, M = 16, 84 s
position 3: 'g' at 13.5 sigma, M = 16, 84 s
position 4: 'c' at 9.8 sigma, M = 16, 84 s
position 5: 'l' at 11.8 sigma, M = 16, 84 s
position 6: '4' at 14.9 sigma, M = 16, 84 s
password: dr3gcl4
4699 captures in 666 s
alignment: the captures moved up to 10.09 ns, with a standard deviation of 1.90 ns
```

The password came out, but it took 4,699 captures and 666 s, 11 minutes, against 259 captures and 37
s through our pickup and its amplifier ("The SPA through the pickup"). On the first position no
candidate stood 5 standard deviations above the others until M = 16, the average of 16 captures per
attempt; at M = 8 the right `d` already led, at 3.8 sigma, but not by enough. spa.py keeps the M it
reached, so the six other positions went at M = 16 from the start, 84 s each. `--averages 16` starts
there from the first position.

![The first character through the probe, at 1 and at 16 captures](docs/img/plain_2_first_character.png)

The gray band is the 35 wrong candidates drawn on top of each other, so it is wider than any one of
them. With one capture per attempt the right `d` hides among them: from 3.5 µs to 8 µs it moves up
to 104 mV away from the reference, and the noise moves the wrong ones up to 164 mV. With the average
of 16 captures the noise shrinks, and `d` stands out: up to 56 mV, against 32 mV at most for the
others.

The run above was made with `--save FILE`, which keeps its averages. Put through the low-pass filter
afterwards, with a script of ours that is not in this repository, they made each character stand out
by at least 49.9 sigma at M = 16, against 7.5 to 14.9 as the run printed.

The same day cpa.py, without `--low-pass`, found the key from 3,000 traces:

```
scope: Siglent Technologies SDS1202X-E over USB (USB0::62701::60986::<serial number>::0::INSTR)
auto offset, probe at +0 V: -0.220 to +0.136 V (-0.136 to +0.092 V at 0.05 and 99.95 %), the larger peaks negative, 1.2 times the others
auto offset: +0.02 V, the window -0.520 to +0.476 V
100 traces: f8690f9d047a061f0d6214e4b2630a2a does not check out, 17 s
200 traces: 82bc944a63303e17f2e1b2332d456179 does not check out, 34 s
300 traces: 6416d097637dd15b34d146332d45af79 does not check out, 51 s
400 traces: 647e1fbe63d6c7aa344063332d1dad79 does not check out, 68 s
500 traces: 64748c03636cc76d344063332d6bba79 does not check out, 85 s
600 traces: 64f5d4c3636c346d344063332d6b6579 does not check out, 103 s
700 traces: 645e33e3636c342d343063332d6b6579 does not check out, 119 s
800 traces: 64723367636ccf2d34ba63332d6b6579 does not check out, 137 s
900 traces: 64723c67636ccf2d343063332d6b6579 does not check out, 154 s
1000 traces: 64723367636ccf2d343063332d6b6579 does not check out, 171 s
1100 traces: 64723367636ccf2d343063332d6b6579 does not check out, 189 s
1200 traces: 6472c267636ccf2d343063332d6b6579 does not check out, 207 s
1300 traces: 64723367636ccf2d343063332d6b6579 does not check out, 225 s
1400 traces: 64723367636ccf2d34fc63332d6b6579 does not check out, 244 s
1500 traces: 64723367636c342d34b563332d6b6579 does not check out, 262 s
1600 traces: 64723367636c342d34b563332d6b6579 does not check out, 280 s
1700 traces: 64723367636c342d349663332d6b6579 does not check out, 299 s
1800 traces: 64723367636c342d340f63332d6b6579 does not check out, 318 s
1900 traces: 64723867636c342d340f63332d6b6579 does not check out, 339 s
2000 traces: 64723367636c342d340f63332d6b6579 does not check out, 358 s
2100 traces: 64723367636c342d340f63332d6b6579 does not check out, 377 s
2200 traces: 64723367636c342d347663332d6b6579 does not check out, 399 s
2300 traces: 64723867636c342d347663332d6b6579 does not check out, 420 s
2400 traces: 64723867636c342d344563332d6b6579 does not check out, 440 s
2500 traces: 64723867636c342d343063332d6b6579 does not check out, 459 s
2600 traces: 64723867636c342d343063332d6b6579 does not check out, 479 s
2700 traces: 64723367636c342d347663332d6b6579 does not check out, 499 s
2800 traces: 64723367636c342d347663332d6b6579 does not check out, 520 s
2900 traces: 64723367636c342d347b63332d6b6579 does not check out, 540 s
3000 traces: 64723367636c342d343063332d6b6579 checks out, 563 s
byte  guess  peak |r|  best wrong  at (us)
   0     64     0.267       0.118    31.29
   1     72     0.191       0.100    37.78
   2     33     0.116       0.106    33.66
   3     67     0.166       0.106    63.03
   4     63     0.365       0.129    34.54
   5     6c     0.203       0.112    43.54
   6     34     0.138       0.115    45.28
   7     2d     0.185       0.115    47.15
   8     34     0.355       0.116    38.03
   9     30     0.105       0.097    56.03
  10     63     0.239       0.107    51.54
  11     33     0.288       0.104    47.03
  12     2d     0.362       0.123    41.04
  13     6b     0.174       0.110    44.15
  14     65     0.245       0.130    59.66
  15     79     0.335       0.164    46.53
key: 64723367636c342d343063332d6b6579
key as text: dr3gcl4-40c3-key
found with 3000 traces in 563 s
alignment: the captures moved up to 16.29 ns, with a standard deviation of 2.97 ns
```

Each key is 16 pairs of hexadecimal digits, byte 0 first. The key came out after 3,000 traces and
563 s, against 200 traces and 33 s through our pickup and its amplifier ("The CPA through the
pickup"). Here the right guesses peak at |r| 0.105 to 0.365, there at 0.400 to 0.908: the same leak
under more noise correlates less, and the weaker the correlation, the more traces it takes for the
right guess to stand clear of the 255 wrong ones. Byte 9, the tenth pair, was the last to come
right: at 3,000 traces its right guess peaks at 0.105, and its best wrong one at 0.097.

The run above was made with `--save FILE` too. Its saved traces, put through the low-pass filter
afterwards with another script of ours (cpa.py's `--load` refuses `--low-pass`), gave the key from a
median of 325 traces over 10 random orders, against 2,600 without the low-pass filter, counted as
"How many captures" does.

That day our first board had jumpers on JP2's pins 2 and 4 and on JP8. By the schematic they do
nothing here: they join T.VCC to the SMA connectors and the crystal's pin to the 20-pin connector,
and nothing was plugged into either.

![The check of "0" through the probe and through the amplifier](docs/img/plain_1_probe_and_lna.png)

The top panel is the probe on T.VCC of our first board; the middle one, the same probe with its tip
on GND next to its own ground clip; the bottom one, our third board, a Notduino with C2 to C7 left
out and pin receptacles at R1, through our pickup and its amplifier, which "The pickup: a
transformer and an amplifier" explains later. All three are captures of the same firmware checking
the wrong password "0", drawn as they came, all three from that earlier day. Their numbers are from
that day too, over the check, from 2.6 µs to 8 µs after the trigger, after spa.py's filter and
alignment:

- The size. The average of 64 captures moves T.VCC about 104 mV from its lowest to its highest
  point. At the oscilloscope's input that is 10 mV, because a 10X probe divides by 10. Through the
  transformer and the amplifier the oscilloscope sees about 1,120 mV.
- The noise. A typical capture, the median one, strays from the average by 8.8 mV rms through the
  probe, and by 13.9 mV through the amplifier. So that day the probe's signal was about 12 times its
  noise, and the amplifier's about 80 times. Averaging 16 captures divides random noise by 4, the
  square root of 16, and that is still short of the amplifier's single capture: the SPA above
  reached 7.5 to 14.9 sigma at M = 16, the amplifier's run 21.0 to 33.7 at M = 1 ("The SPA through
  the pickup").
- Where the noise comes from. With its tip on GND, where there is nothing to measure, the probe
  still shows 5.0 mV rms in each capture, after the filter but before the alignment, against 9.1 mV
  on T.VCC (8.8 mV once lined up). Split by frequency, a typical capture on T.VCC carries 8.2 mV rms
  above 20 MHz and 4.0 mV from 0.5 MHz to 20 MHz. About 2.2 mV of the fast part is the
  oscilloscope's own noise: it is spread evenly up to 250 MHz, the highest frequency these captures
  can show, far above the 20 MHz limit, and it is the same in all our captures at spa.py's 0.1 V a
  division. The 10X probe divides the chip's signal by 10 before the oscilloscope adds that noise,
  so at the probe tip it counts ten times. Most of the rest sits in two places. One is a line around
  24 MHz, a single frequency: three times the chip's clock, but it does not keep step with the
  chip's work, and we have not found its source. The other is from 80 MHz to 110 MHz, where the
  strongest line is at 87.8 MHz, in the FM radio band (87.5 MHz to 108 MHz in most countries), with
  others from 92.6 MHz to 106.1 MHz in our runs. The 87.8 MHz line is an FM station: a radio
  receiver, a HackRF, tuned there played a strong music station. The oscilloscope's 20 MHz limit
  weakens these lines without taking them out. `--low-pass` takes almost all of them out of the
  traces that spa.py and cpa.py use ("The filter"). "Less noise: a ground spring or a coax cable"
  looks for where they get in on our second board.
- Two spikes. With the tip on GND the average stays within about 12 mV except at the two edges of
  the trigger pulse, where it jumps by about 60 mV. They come with the trigger pin's switching, not
  with the check, and the same two spikes sit at 0 µs and 2.25 µs in the top panel.
- The direction. More current pulls T.VCC down, so the probe shows the chip's work as dips. Our
  pickup's transformer, connected the other way round on its bench ("The pickup's bench"), shows
  dips too; the right way round it would show peaks.

On the day of the lessons the same board and probe gave a smaller signal and much less noise,
measured the same way: the average spanned 76 mV, and a typical capture strayed from it by 3.0 mV
rms (3.5 mV before the alignment), so the signal was about 25 times the noise.

### Along the supply

![The three points along the supply, drawn](docs/img/setup_along_supply.png)

![The check of "0" at three points of the supply](docs/img/plain_3_along_the_supply.png)

Here, on that earlier day, the probe moved along the supply of our first board while the chip ran
the same check. From 2.6 µs to 8 µs the average moves by 2.1 mV rms at T.+3.3V, where the supply
comes in, about as little as the 1.8 mV with the tip on GND; by 2.9 mV at R1's other end, after R5
and C6; and by 18.8 mV at T.VCC, after the shunt. These are rms values, a kind of average size, so
they come out smaller than spans from lowest to highest such as the 104 mV of "What the probe sees".
Between the trigger's edges the capacitors hold the supply's end of R1 still, and the chip's current
shows after the shunt. At T.+3.3V the supply already came in about as quiet as with the tip on GND,
so these captures cannot show the R5 and C6 filter at work. The spikes at the trigger's edges show
at every point: about 60 mV at T.+3.3V, as with the tip on GND, and about 130 mV at R1's other end,
which also feeds AVCC and the trigger pin.

### A second board, with only C1 on its supply

![The second Notduino](docs/img/plain_nobulk.jpg)

Our second Notduino has R1 of 51 Ω like the first, R5 and the 8 MHz crystal, but C2 to C7 are left
out, so of the supply's capacitors only C1, 100 nF, remains, after R5. For the parts we plug in and
take out, the LED of the next part in C3's holes and later a capacitor in C6's, we use Mill-Max
0132-0-15-15-30-27-04-0 pin receptacles: their tail, 0.020 in (0.51 mm) across, fits the board's
small holes and is soldered there, and they take leads from 0.015 in to 0.025 in (0.38 mm to
0.64 mm) across [29]. Its chip was new: the one whose fuses "A new chip" reads. In these runs no
jumper sat on JP2, JP8 or JP9, as "Build the board" asks, but for the coax runs of "Less noise: a
ground spring or a coax cable". The serial adapter and the probes go where they went on the first
board.

With the LED off, the SPA found the password at M = 1: 259 captures in 38 s, the fewest spa.py takes
for 7 characters (a reference and 36 candidates a position), as through our pickup and its
amplifier, but at 5.5 to 10.4 sigma against their 21.0 to 33.7 ("The SPA through the pickup"). Two
later runs stayed at M = 1 too, at 14.1 to 30.2 sigma. The CPA found the key from 800 traces in 133
s. The chip's signal at T.VCC was a little smaller than on the first board that same day, 87 mV
against 104 mV over the check ("What the probe sees"), but each capture carried less noise: 3.7 mV
rms against 8.8 mV. Most of the difference was fast: before the alignment, a typical capture carried
3.4 mV above 20 MHz, against the first board's 8.2 mV, and 2.0 mV from 0.5 MHz to 20 MHz, against
4.0 mV. On the day of the lessons the first board itself carried less, measured the same way: 3.0
mV, and 3.5 mV before the alignment ("What the probe sees"), against this board's 3.7 mV and 3.9 mV
on that earlier day. How much radio the wires pick up depends on how they lie and what is near them:
on this one board, without C6, the noise above 20 MHz, the oscilloscope's own 2.2 mV included,
ranged from 2.6 mV to 3.7 mV in our runs of that day, and up to 17.9 mV the next morning ("Less
noise: a ground spring or a coax cable"). So we cannot say which difference between the two boards
counts most: their wires, their chips, their capacitors or the hour. Build the kit as NewAE ships
it, as "You need" says: this second board is an experiment. The next part tests a bulk capacitor
alone.

### Noise on purpose: the LED

To show what noise does, we add some on purpose: a red LED that blinks 100,000 times a second on the
board's supply. At that speed it looks lit all the time.

You do not need to make noise like ours: we add it only so that you can see captures with different
noise, compare them and see what each change does. On the second board the LED's long leg (the
anode) sits in the hole of C3's socket nearer R1, on the supply between R5 and R1. Its short leg
goes by the white wire to IO7 of the Bus Pirate 6, whose GND wire goes to one of JP2's GND pins.
JP2's six pins sit as the schematic draws them: the row next to R1 holds R1's two ends, the middle
row goes to the SMA connectors, and the row next to the JP2 label, pins 5 and 6, is GND. When IO7 is
low the LED is on, when IO7 is high it is off. The Bus Pirate 6 has a 120 Ω series resistor on each
IO pin [28], which limits the LED's current; with another tool, put about 120 Ω in series with the
LED. Wire the LED and the Bus Pirate's GND with the serial adapter unplugged, as for any wire ("Good
habits"). The commands below set it blinking at 100 kHz.

On a kit built as NewAE ships it, C3's holes hold their capacitor. JP2's pin 1, R1's supply side, is
the same point for the LED's long leg. We have not tried the LED on that board, whose C6 holds the
supply nearly still ("The board").

![JP2's three rows of pins](docs/img/plain_jp2.jpg)

JP2 on our first board, here without its jumper; the second board's is the same.

![The LED and the Bus Pirate 6 on the second board, drawn](docs/img/setup_led.png)

Here we kept R5 at 51 Ω for this experiment, because the mountains below come from it. The LED's
current goes through R5 too and pulls T.VCC down: in DC it read 3.08 V on average with the LED off,
and 2.91 V with it blinking. Smoothed, each point replaced by the average of the 250 ns around it,
T.VCC stayed under 2.9 V with the LED blinking for about 5 µs of every 10 µs, down to about 2.8 V.
That is below the 3.0 V that "The probes" asks for. The reset at low voltage of "The shunt's size"
acts on drops that last more than 2 µs [8], so a chip whose level sits near 2.9 V may reset. Ours
kept running. If yours resets with the LED blinking, put a wire in R5's place; we have not tried the
LED that way.

#### Set the LED blinking

Plug the Bus Pirate 6 into the PC, and open it in a serial terminal: it shows up as two serial
ports, and its terminal is the one that answers when you press Enter. With miniterm, leave out
`--dtr 0` and add `--eol CR`: our runs opened its port with DTR on and ended each command with a CR
alone. If it first asks about VT100 color mode, answer `n`. Then type the text after each `>` and
press Enter: `m dio`, `W 3.3`, `G 7`, then `100kHz` and `50%` when it asks. The other lines are its
answers. We used the Bus Pirate firmware of its main branch at commit e348f3c:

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
voltage there to work [28]. Leave VOUT unconnected. `G 7` makes IO7 switch at 100 kHz, high
half of the time and low the other half. `g` stops it.

#### What the LED does

![The LED in C3's socket](docs/img/plain_nobulk_led.jpg)

![The second board with the LED and the Bus Pirate 6](docs/img/plain_nobulk_bench.jpg)

With the LED blinking, the oscilloscope shows mountains: T.VCC climbs and falls every 10 µs, with
the chip's fast wiggles on top. Here at 5 µs a division, the time base cpa.py leaves on the
oscilloscope, where seven of them fit on the screen (spa.py's 2 µs a division shows fewer and wider
ones):

![The LED blinking: mountains](docs/img/plain_screen_led_on.jpg)

With the LED off, the same screen shows only the chip's wiggles, on a flat line:

![The LED off: no mountains](docs/img/plain_screen_led_off.jpg)

Why the mountains, and why they go away when the LED stops: the LED takes its current from the
supply between R5 and R1, the same point that feeds R1 and the chip. On this board only C1's
100 nF sits there. When IO7 goes low and the LED lights, its current comes out of C1, faster than
R5 can bring it back, so the voltage there slides down; when IO7 goes high and the LED goes dark,
R5 fills C1 up again, and the voltage slides back up. T.VCC sits on the other side of R1 from that
point, so it slides with it, 100,000 times a second. Each slide lasts 5 µs, until the LED switches
again. The climb curves as a capacitor filling through a resistor does, on a time scale of
51 Ω × 100 nF = 5.1 µs; the fall is faster, because the lit LED drains C1 too. With the LED off,
nothing on the supply switches like that: the point moves only with the chip's own current, and the
probe sees the chip's work and the noise.

![The LED's mountains at T.VCC, and a bulk capacitor](docs/img/plain_4_led_mountains.png)

Smoothed the same way, which leaves the chip's wiggles out (250 ns are two ticks of its clock), each
capture spans about 46 mV with the LED off and about 200 mV with it on. Then we soldered a 220 µF
electrolytic at C6: with the LED on, captures taken the same way span about 33 mV, and the mountains
are gone. The LED's current now comes out of the big capacitor, whose voltage hardly moves.

With the LED on and no bulk capacitor, the SPA needed M = 4: 1,147 captures in 163 s. The CPA took
2,200 traces and 397 s. Each capture carried 5.0 mV rms of noise after spa.py's filter, against
3.7 mV with the LED off: the filter, which weakens what is slower than 0.5 MHz and takes away
almost all of what is slower than 0.3 MHz, takes most of the 100 kHz mountains out.

With 220 µF at C6, one run each:

| Second board, 220 µF at C6 | LED off | LED at 100 kHz |
|---|---|---|
| SPA | M rose from 1 to 8: 2,035 captures in 288 s | M rose from 1 to 8: 1,332 captures in 190 s |
| CPA | 700 traces in 116 s | 1,100 traces in 185 s |

The capacitor took the mountains away, but it did not make the SPA better: with the LED off it went
from M = 1 to M = 8. The chip's signal at T.VCC stayed the same, 90 mV against 87 mV, while each
capture's noise went from 3.7 mV to 6.5 mV rms. Before the alignment it went from 3.9 mV to 7.2 mV,
and all of the rise was above 20 MHz (7.1 mV there against 3.4 mV), most of it in the line at 87.8
MHz, three times as strong as without the capacitor: 5.8 mV against 2.0 mV. With the LED on, the SPA
took about as long with the capacitor as without it, and the CPA half the traces, but the chip's
signal at T.VCC came out smaller with the capacitor, 66 mV against 82 mV, for a reason we did not
find. We then took the capacitor off again: with the LED off the noise came back to 3.5 mV, the line
to 2.1 mV, and the SPA to M = 1 in 38 s. But we had moved the board and its wires to solder each
time, and the radio a wire picks up changes with how it lies. So the next morning, the LED off, we
plugged the capacitor into receptacles at C6 and took it out again, with the board on and no wire
moved: the FM band read 17.7, 17.1 and 16.4 mV, out, in and out. The capacitor did not bring that
noise: that morning the band read 3.4 mV to 5.7 mV before the coax test of "Less noise: a ground
spring or a coax cable", and 16.4 mV to 17.7 mV after it. With the LED on, out, in and out, the
smoothed captures spanned 201, 29 and 201 mV.

![Pin receptacles at C6, with the capacitor in them](docs/img/plain_receptacles.jpg)

The 220 µF capacitor in the receptacles at C6; C8, C9 and the crystal sit in receptacles too.

### Less noise: a ground spring or a coax cable

On the morning of these tests, most of the noise through the probe with its long ground clip, on
our second board, was in the FM band, whose strongest line, at 87.8 MHz, is a music station ("What
the probe sees"). To find
where it gets in, we took captures on that board, the LED off. The first row below was triggered
as usual, with the trigger probe on T.TRIG. For the others the oscilloscope ran on its own, with
no trigger, the trigger probe's tip on GND next to its clip, and we changed one thing at a time:

| The probe on channel 1, at 10X | FM band, 80 MHz to 110 MHz, rms |
|---|---|
| Off the board, its ground clip on its own tip | 0.86 mV |
| Tip on GND next to its clip, the board off | 0.88 mV |
| The same, the board on | 0.84 mV |
| Tip on T.VCC, the long ground clip on the board's GND | 8.1 mV |
| The same, the serial adapter unplugged, so the board off | 4.3 mV |

We think the radio gets in through the loop that the tip on T.VCC, the long ground clip and the
board between T.VCC and the clip's GND make: a radio wave through a loop of wire makes a voltage
around it, as in an antenna. The steps above fit that, but none changed the loop alone. The board
does not need power for it: with the serial adapter unplugged, which also turned the board off,
the FM band fell to about half. On this board, with the tip on GND next to its clip, the FM band
fell to the oscilloscope's own noise; on our first board, the day before, a triggered capture with
the tip on GND next to its clip still carried about 3 mV rms in the FM band, so there the radio
also got in another way. It also changes from run to run: taken off for the coax test below and
put back on the same points, the clip gave 17.7 mV where it had given 4.6 mV, and the SPA took
19 minutes where it had taken 69 s.

![The long ground clip's loop and the ground spring's, drawn](docs/img/setup_spring.png)

A ground spring makes that loop tiny. Take the hook off the probe: the spring goes onto the metal
ring behind the tip, which is the probe's ground, and its free end touches a GND point a few
millimeters away. Ours touched one of JP2's GND pins while the tip sat on T.VCC's solder joint, both
from the back of the board. To reach the back, turn the board over with the serial adapter
unplugged, onto something that does not conduct, and check that the trigger probe's hook and clip
are still in place before you plug the adapter in:

![The ground spring on T.VCC, from the back of the board](docs/img/plain_spring.jpg)

The spring is the oscilloscope's ground, as the clip was, so its free end goes on GND only: on JP2's
pin 5 or 6, with no jumper on JP2, as "Build the board" asks. Pins 1 and 2, the row next to R1, are
R1's two ends, and the spring on either would join it to GND, a short circuit ("The oscilloscope's
ground"). With the board off, check with the multimeter on its ohms range that the pin you will
touch reads under 1 Ω to the GND test point next to the RST button, and still does after a few
seconds. Type `venv\Scripts\python spa.py --port COM5 --probe` without pressing Enter (our runs with
the spring had no `--low-pass`); with the board off, put the probe in place, then plug in the serial
adapter and press Enter with your other hand. We held the probe by hand for the whole run, 38 s of
captures after a few seconds of setting up, and two of our three tries lost the contact: hold it
still, or fix it in place with tape, which we have not tried. If it slips, lift it off, press Ctrl+C
and unplug the serial adapter before you put it back. The coax cable below needs no hand on the
board. With the spring, each capture carried 2.1 mV rms of noise, the FM band fell to 0.9 mV, and
the SPA found the password at M = 1 with 25.5 to 32.9 sigma, about what our pickup and its amplifier
gave ("The SPA through the pickup").

NewAE's guide connects the oscilloscope through the SMA connector [1], and a coax cable leaves
almost no loop at the board: its shield joins the board's GND right at the connector. With the
serial adapter unplugged, take the 10X probe off T.VCC and off channel 1, and put a jumper on JP2's
pins 2 and 4, one above the other in the column nearer the T.VCC test point (the row next to R1 and
the middle row): it joins T.VCC to the SMA connectors. Never put it across the row next to R1, which
shorts R1. Then run a coax cable from either SMA connector to channel 1. Put no 50 Ω terminator on
channel 1 here: the SMA connector carries T.VCC's 3 V, and 50 Ω would draw about 20 mA through R5
and R1 and pull T.VCC down to about 1 V, where the chip resets. The cable does not divide the
signal, so channel 1 is set to 1X: `--coax` sets AC coupling, 1X and 0.02 V a division. If spa.py or
cpa.py asks for `a larger volts per division`, add `--volts-per-div 0.05`, one step above that 0.02.
Unlike the probe at 1X below, the cable keeps the chip's fast changes: 79 mV came through it,
against 81 mV to 84 mV through the 10X probe. If the jumper is off, under 2 % of the signal reaches
the cable, and spa.py slows down without failing: our run climbed to M = 16 and had found five
characters when we stopped it, 9 minutes in.

![The jumper on JP2 and the coax cable from X1, drawn](docs/img/setup_coax.png)

![The coax cable from the SMA connector to channel 1](docs/img/plain_coax.jpg)

With the password firmware for spa.py and the AES firmware for cpa.py (loaded as "Load the firmware"
and "Run the CPA yourself" say):

```
venv\Scripts\python spa.py --port COM5 --coax
venv\Scripts\python cpa.py --port COM5 --coax --traces 10000 --every 100
```

Through the cable at those settings, each capture carried 1.3 mV rms of noise and the FM band
0.6 mV; the SPA found the password at M = 1 with 26.9 to 36.9 sigma, in 37 s, and the CPA found
the key from 300 traces in 48 s. With the long ground clip the CPA had taken 800 traces and 133 s
on this board the day before. Later that morning, with another USB hub, the Bus Pirate plugged in
again and the cable put back, each capture carried 1.8 mV rms of noise and the FM band 1.5 mV:
`spa.py --coax` took 38 s at M = 1 with 9.7 to 15.3 sigma, and `cpa.py --coax` 400 traces and
67 s.

![The noise of one capture, frequency by frequency](docs/img/plain_5_noise_by_frequency.png)

Each line is the noise left in a capture once the average of its 64 is taken out, frequency by
frequency, and at each frequency the middle one of the 64 captures. With the long ground clip the
FM stations stand up from 88 MHz to 106 MHz, 2.9 mV at 87.8 MHz; with the spring and the cable
the 87.8 MHz line falls about ten times, to 0.2 mV and 0.3 mV. Above about 10 MHz the cable's
line sits lower, outside its spikes, because the cable does not divide the signal by 10 before the
oscilloscope adds its own noise, as the 10X probe does ("What the probe sees"). All three lines
show spikes at multiples of 8 MHz, the chip's clock, strongest at 16 and 32 MHz; on the cable's
lower floor they show up to about 110 MHz. These 64 captures are not lined up: their timing
spreads by about 0.6 ns (standard deviation), so the average does not take the clock's edges out.

Keep the probe at 10X: at 1X our probe, a Siglent PP215, passes only DC to 6 MHz [20], the chip's
signal through it fell from about 81 mV to 14 to 20 mV, and the SPA found no seventh character
even at M = 256, after 71 minutes; at 10X, before and after, it took 74 s and 37 s. Keep the
20 MHz limit on, as spa.py and cpa.py set it: each capture's noise was 24.3 mV rms with it off,
against 5.6 mV with it on, and almost all of the difference was FM radio.

On the second board, the LED off, that morning:

| Second board, the LED off | Noise in one capture, rms | FM band, rms | SPA |
|---|---|---|---|
| 10X probe, long ground clip | 3.7 mV to 14.7 mV | 3.4 mV to 17.7 mV | M = 1 to 32: 37 s to 19 minutes |
| 10X probe, ground spring | 2.1 mV | 0.9 mV | M = 1: 38 s, 25.5 to 32.9 sigma |
| Coax cable, 1X, `--coax` | 1.3 mV, later 1.8 mV | 0.6 mV, later 1.5 mV | M = 1: 37 s to 38 s, 9.7 to 36.9 sigma |
| Probe at 1X | 1.2 mV to 1.9 mV, on a signal of 14 mV to 20 mV | 0.7 mV to 0.8 mV | not found in 71 minutes |

At 8 MHz, through the coax cable, `--low-pass` ("The filter") saved no captures on our third board
with a 10 Ω shunt ("A bigger shunt: more signal, and more noise" has those runs), so we leave it off
there. We have not run spa.py or cpa.py with `--low-pass` and the ground spring.

## The parasite radio

The probe's long ground lead picks up more than noise: the strongest line of its FM band, at
87.8 MHz, is a music station ("Less noise: a ground spring or a coax cable"). parasite_radio.py
plays that station on the PC, out of the oscilloscope's own samples: a parasite radio, living off a
wire that nobody meant as an antenna. It needs the 10X probe on channel 1, its long ground clip on
GND with the lead hanging and its tip on T.VCC, as in "The probes". It talks only to the
oscilloscope, so the board may run any firmware; with the board off, "Less noise: a ground spring or a coax cable" measured
about half the FM.

An FM station sends a wave at its frequency, here 87.8 million times a second, and the music
moves that frequency up and down by up to 75 kHz [30]. The program sets the oscilloscope to take
14 million samples, 5 million a second, for 2.8 s, with the 20 MHz limit off so that 87.8 MHz gets
through. That is far too slow for 87.8 MHz, and that is the trick: a wave faster than half the
sample rate shows up in the samples as a slower one, folded down to its distance from the nearest
multiple of the sample rate. This is called aliasing. 90 MHz is the multiple of 5 MHz nearest to
87.8 MHz, so the station lands at 2.2 MHz, and so do the chip's own clock lines: 8 MHz lands at
2 MHz, and 16 MHz at 1 MHz. The program keeps a band 240 kHz wide around 2.2 MHz, follows how the
frequency there moves, and that movement is the sound: it filters it to 15 kHz and undoes the
station's boost of the high notes, as an FM radio does, and plays it.

![The parasite radio: the station folded down, and demodulated](docs/img/radio_1_spectrum.png)

A stereo station also sends a 19 kHz tone, the pilot, and its stereo part, left minus right,
around 38 kHz [30]. In our live runs at these settings, the pilot stood 59 dB to 61 dB above the
rest of 17 kHz to 21 kHz over each 2.8 s piece, about 1,000 times in voltage: the program read
the station right. The other lines and humps of the upper plot are the rest of what the probe picks
up, folded down too. This is the radio that the 20 MHz limit weakens in spa.py's and cpa.py's
captures; `--low-pass` takes almost all of it out of the traces they use ("The filter").

[docs/audio/parasite_radio.wav](docs/audio/parasite_radio.wav) is the sound of the capture in
the figure: 2.8 s of the station, Rock FM, as parasite_radio.py plays it with `--station 87.8`.
Download it and play it. The sound is Rock FM's broadcast, not ours, and the repository's license
does not cover it.

From the `rfsnitch` folder:

```
venv\Scripts\python parasite_radio.py --scope 192.168.1.50 --station 87.8
venv\Scripts\python parasite_radio.py --scope 192.168.1.50 --station 87.8 --wav radio.wav
```

Put the frequency of a strong FM station where you are in place of 87.8, and the oscilloscope's
LAN address, from its LAN settings, in place of 192.168.1.50. Without `--scope` it tries the
address in `RFSNITCH_SCOPE_LAN`, then USB, as spa.py does. Ctrl+C stops it, and `--wav` keeps all
the sound in a file. Without `--station` it looks at every place where broadcast channels fold and
takes the one whose pilot stands out most; stations that fold onto the same place cannot be told
apart, so it names them all, and the one it takes may not be the one you want. In the United
States, add `--deemphasis 75` [30].

The default, `--time-per-div 0.2`, gives pieces of 2.8 s; `0.1` gives 1.4 s and `0.5` gives 7 s.
We liked 0.2 best. A capture took 2.4 s to come in over the LAN and 19 s over USB, so use the LAN:
you hear 2.8 s of sound, then a few seconds of silence while the next piece comes in. The sound
plays through winsound on Windows, aplay on Linux and afplay on macOS; we have tried only Windows.

## The pickup: a transformer and an amplifier

Our pickup reads the shunt in another way: a small transformer across it, with a 100 nF capacitor in
series, passes the changes of its voltage to an amplifier. The probe of the lessons reads one end of
the shunt against GND; the pickup reads the voltage across the shunt and puts no ground clip on it
("Across the shunt with two probes and Math").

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
T1-1T-X65+, is 1:1: the secondary gives about the voltage the primary gets [31], so it does not make
the signal bigger. It is made for changes from 0.08 MHz to 200 MHz [31], and the chip's bursts, 8
million a second, fall inside that range. At 8 MHz the transformer does not hold back the changes as
a lone coil would: "Impedance: the pickup on the shunt" below says why. No wire inside the
transformer joins its two coils: the voltage gets across through the core. If you swap the two ends
of either coil, the voltage on the secondary turns upside down. We call the transformer with its 100
nF capacitor the pickup.

![A transformer with a steady and with a changing current](docs/img/concept_transformer.png)

A capacitor alone, from one end of the shunt to the amplifier, also passes the changes, and with
nothing else on the supply it did about as well in our tests. But a supply is never perfectly
steady. When it moves slowly, both ends of the shunt move together, and a capacitor alone passes
that movement on, because the amplifier then sees one end of the shunt against GND. The primary sits
across the shunt, so the transformer gets only the difference between the two ends, and a slow
movement of the whole supply hardly reaches it. A fast one does: the chip's side of the shunt holds
a little charge, like a small capacitor, and following a fast movement takes a current through the
shunt. In our tests on our third board, an LED on the same supply, blinking 100,000 times a second,
got through the transformer about 56 times less than through a capacitor alone. At 3 MHz it got
through the transformer a third to a half as much as through the capacitor, and above about 9 MHz
more than through the capacitor.

### The amplifier and the 50 Ω load

The voltage across the shunt is small, so an amplifier makes it bigger before the oscilloscope
records it. Ours is an LNA, a low noise amplifier, made to add little noise of its own. Noise is the
random wiggle that every circuit adds. The amplifier's gain is how many times bigger it makes the
signal. The module is printed "Gain: 32dB" and "Vcc: 5V": decibels (dB) measure a ratio, and 32 dB
is about 40 times in voltage. On the Notduino with our earlier pickup ("Our pickup"), we measured
the part of the chip's signal at the clock's frequency, 8 MHz, a smooth wave that rises and falls
once each tick: 12 mV peak to peak (from its lowest to its highest) at the chip's VCC pin, and 382
mV at the amplifier's output. That is 32 times bigger, through the transformer and the amplifier
together: a little less than the 40 times of the print, and the transformer takes a small part of
that [31].

A coax cable made for 50 Ω, a wire inside a round shield, takes the amplifier's output to the
oscilloscope. Amplifiers made for radio, like this one, are made to feed a 50 Ω load, the
resistance at the far end of the cable: their gain is given for it, and the cable passes the signal
cleanly into 50 Ω only. Into any other load, part of the signal bounces back up the cable, nearly
all of it at 1 MΩ, and the oscilloscope's input is 1 MΩ. So a terminator, a 50 Ω resistor in a
small plug on channel 1, gives the amplifier the load it is made for.

### Where the secondary gets its ground

The secondary's two ends go to the transformer's SMA connector, a small round connector that screws
on: one end to its center pin, the other to its shell, the metal round it. Nothing else touches the
secondary, so it has no ground of its own, like a battery on a table. The amplifier screws onto that
SMA, so the shell joins one end of the secondary to the amplifier's ground, and the coax's shield
joins that ground to the oscilloscope's. That end becomes their 0 V. The changing field pushes along
the coil, and that push is the voltage between its two ends: with one end held at the ground, it
moves the other end, the one on the center pin, above and below it:

![Where the secondary gets its ground](docs/img/concept_ground.png)

On our bench the oscilloscope's ground also meets the board's GND, through other cables: a USB cable
has a ground wire, and the oscilloscope and the serial adapter both go to the PC by USB.

### Impedance: the pickup on the shunt

Impedance is how much a part holds back a current that changes, in ohms. For a resistor it is its
resistance, at any speed of change. A capacitor holds back slow changes more than fast ones, and a
coil fast ones more than slow ones. The transformer is sold as a 50 Ω part, made to sit between 50 Ω
on each side, but there is no 50 Ω inside it. At the chip's 8 MHz, well inside its range, the
secondary gets about the primary's voltage and both coils carry about the same current, so by
V = I × R the primary behaves like the load on the secondary. That load is the amplifier's input,
50 Ω, says its seller, so the pickup puts about 50 Ω across the 10 Ω shunt. Each change of the
chip's current splits between the two, and a sixth of it goes through the pickup. So each
milliampere of change makes 8.3 mV across the shunt, against 10 mV without the pickup, and the
amplifier gets about that voltage:

![Impedance, and the pickup across the shunt](docs/img/concept_impedance.png)

The 100 nF in series with the primary keeps steady current out of it. To a steady current the
primary is only a coil of wire, a fraction of an ohm, so without the capacitor most of the chip's
steady current would take that easy path around the 10 Ω shunt, through the coil. At the chip's 8
MHz the capacitor holds back almost nothing:

![What the pickup's capacitor does](docs/img/concept_bypass.png)

### What the transformer keeps away from the amplifier

At power-on a capacitor alone and the transformer differ too. Our third board has no large capacitor
on its supply to slow it down, so when it powers up, its supply rises from 0 V to about 3 V in 20 to
100 µs. A capacitor alone passes the fast part of that rise to the amplifier as a pulse, and the
transformer only the small difference across the shunt:

![What the transformer keeps away from the amplifier at power-on](docs/img/concept_protect.png)

The amplifier's seller gives no limit for its input, so we do not know whether 820 mV would harm it.
Through the transformer, the most that came out was 72 mV.

### A differential probe, and the pickup

A differential probe does the subtraction in the probe. It has two tips, neither of them a ground
clip, and an amplifier that sends their difference to one channel [11], as long as both tips stay
within the voltages its manual allows [32]. It ignores what is common to both ends of the shunt far
better than two probes and Math, over a wider range of frequencies [11], [32]. "A differential
probe: NewAE's CW501" puts one on two of our boards, next to a 10X probe and next to the pickup.

Our pickup puts no ground on the shunt either, so it makes no short. The transformer's primary sits
across the shunt and touches no ground, no wire joins it to the secondary, and one end of the
secondary becomes the oscilloscope's ground ("Where the secondary gets its ground"). Its data sheet
promises nothing about how much voltage it can hold between its two coils [31], so keep it on
low-voltage boards like this one, at 3.3 V or 5 V. "The transformer" says how much of a moving
supply still gets through it.

![Across the shunt with no ground clip on it](docs/img/ground_differential.png)

### What the pickup needs

On top of the bench of "With only an oscilloscope", the pickup needs what follows.

- An ATmega328P board with a 10 Ω shunt in the chip's supply, like the Notduino of the lessons: a 10
  Ω resistor at R1 in place of the kit's 51 Ω ("The shunt's size" says why the pickup takes the
  smaller one), or our plug-in pickup, which carries its own ("Our pickup"). As in "Build the
  board", put no jumper on JP2, JP8 or JP9. On JP2 a jumper would short the shunt or join the chip's
  supply to the board's SMA connectors, and on JP8 and JP9 it would join the crystal to the board's
  20-pin connector. With the firmware running, T.VCC should read 3.0 V or more, as "The probes"
  says. We kept R5 at 51 Ω on our third board ("The setups side by side"), in its runs with the LED
  too.
- The pickup: a Mini-Circuits T1-1T-X65+ transformer [31] with a 100 nF C0G capacitor ("The
  transformer" and "Impedance: the pickup on the shunt" say what they do). The primary (pins 4 and
  6; pin 6 is at the index mark on the body) goes across the shunt, with the capacitor in series in
  one of its legs. The secondary goes to an SMA connector: pin 3 to its center, pin 1 to its shell.
  Pin 2, the secondary's center tap (its middle), and pin 5 stay unconnected ("Our pickup" has
  photos and drawings of ours). C0G, also called NP0, is a ceramic whose value stays put with
  temperature and time.
- The amplifier: an LNA module sold for 10 kHz to 3 GHz and 32 dB of gain, with SMA connectors. Ours
  sits on SMA adapters screwed between it and the transformer's SMA connector ("Our pickup"), and
  takes 5 V from its USB-C socket. Power it from a USB hub that does not feed the USB-serial
  adapter, as we do: on our bench, plugging it into the adapter's hub reset the chip 3 times in 6.
- A 50 Ω coax cable from the amplifier's SMA to the oscilloscope's input connector, a BNC, and a 50
  Ω feed-through terminator for channel 1 (see "The amplifier and the 50 Ω load").
- Jumper wires, USB cables for the adapter, the amplifier and the oscilloscope, and a USB hub for
  the amplifier that does not feed the USB-serial adapter.
- Optional, for the noise: a Bus Pirate 6 [28] and a red LED.

### Parts that are not ideal

For the lessons and the pickup you need change nothing: both attacks worked with the parts we had.
Some capacitors on our boards are not C0G, and not all our resistors are thin film. We have not
measured what that changes on our bench. What to know about them:

- Ceramic capacitors come in classes. Those of class 2, such as X7R, are made of barium titanate
  [33], [34]. Their value changes with the DC voltage across them and with temperature, while C0G,
  of class 1, barely changes [34]. They are also piezoelectric: a voltage makes them move, and a
  knock or a vibration makes a voltage across them [33], as in a microphone. Murata lists class 2
  for decoupling, the job of C1 to C5, which keep the supply steady, and class 1 for tuning and
  matching [34], jobs where the value must stay put. The 100 nF in series with the transformer's
  primary carries the signal, which is why "What the pickup needs" asks for a C0G one there.
- Thin film resistors add less noise of their own than thick film ones: "Thin film exhibits lower
  noise, beneficial for low-level analog signals" [35].

### Plug-in shunts

To try several shunts on one board, we made them plug in. It is a quick hack, not a good part:

![A plug-in shunt, step by step](docs/img/shunt_plug_steps.jpg)

1. Cut the legs off an LED: in our receptacles they hold better than the resistor's own legs.
   Check that they fit yours: ours take legs 0.38 mm to 0.64 mm across [29]. Solder one to each leg
   of the resistor, and keep everything as short as you can.
2. Cover the joints and the body with a resin that sets under ultraviolet light, and set it with a
   UV lamp, so that nothing moves. Do not look into the lamp, and keep the resin off your skin
   until it has set.
3. Write the value on the resin with a permanent marker.
4. Cover the writing with clear tape, and put superglue on the tape, so that isopropyl alcohol, used
   to clean boards, does not wipe the marker off.
5. Ours: 10 Ω, 22 Ω and 51 Ω.
6. Desolder R1 and solder a pin receptacle in each of its two holes, the receptacles of "A second
   board, with only C1 on its supply". A shunt then plugs in R1's place. Swap shunts with the serial
   adapter unplugged: with R1 out, AVCC keeps the supply and VCC has none.

The receptacles and the extra legs add a little resistance of their own and act a little like a
coil ("The coil"), and a contact that moves changes what you measure. They are fine for comparing
shunts on the bench. For a board you keep, solder the shunt.

### Wire it

Wire everything with all the USB cables unplugged. On the Notduino, the pins come from its schematic
[1]:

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
| The amplifier's input, RFin on ours | The transformer's SMA |
| The amplifier's output, RFout on ours, by the coax cable | Channel 1, through the 50 Ω terminator |
| The oscilloscope's USB port, at the back | The PC |

The trigger probe's ground clip is joined to the oscilloscope's ground: put it on GND only ("The
oscilloscope's ground" says why). Keep its switch at 1X, as in the lessons; at 10X, where the probe
divides the voltage by 10, it triggers too, at the level spa.py sets. Screw on both of the
amplifier's cables before you plug in its USB-C, and never plug or unplug them while it has power:
its seller forbids it.

### The pickup's bench

<p align="center">
  <img src="docs/img/bench_overview.jpg" width="720" alt="The whole bench seen from above">
</p>
<p align="center">
  <img src="docs/img/bench_closeup.jpg" height="400" alt="The target board and the Bus Pirate 6">
  <img src="docs/img/bench_lna.jpg" height="400" alt="The amplifier on the transformer">
</p>

- The oscilloscope, a Siglent SDS1202X-E [14]. Two signal cables go into its front: the amplifier's
  output into channel 1, through the small black block (a 50 Ω terminator), and the trigger probe
  into EXT. A USB cable at the back goes to the PC, which sets up the oscilloscope and reads every
  capture. Its screen shows the trigger menu: it starts a capture when the signal at EXT rises
  (Source EXT, Slope Rising). spa.py and cpa.py set channel 1 (or the channel that `--channel`
  names), the time scale and the trigger themselves, and turn the other channel off.
- The purple board is the target, our third Notduino [1]. Its long black chip is an ATmega328P [8],
  with an 8 MHz crystal next to it, the part that sets the speed of the chip's clock. It runs at 3.3
  V and holds the password.
- The shunt is a 10 Ω resistor, and the pickup is our name for the transformer with its 100 nF
  capacitor. On our third board they are one part, held together by epoxy, that plugs in and comes
  out ("Our pickup"). The red clip takes the board's VCC to one end of the shunt, and the other end
  feeds the chip's VCC pin, so the current into that pin goes through the shunt. On a Notduino built
  from NewAE's kit, the shunt is R1 and the pickup is soldered across it ("What the pickup needs"
  and "Wire it" say where each part goes). On this bench the transformer is connected the other way
  round, so our traces through it show the chip's work as dips, as the probe does; the right way
  round they would show peaks. Either way works: spa.py compares traces with each other, and
  cpa.py's statistics ignore the sign.
- The small green board is the amplifier, the LNA. Its input sits on the transformer's SMA
  connector, a small round connector that screws on, and it makes the transformer's tiny signal
  bigger. A USB-C cable powers it, and the coax cable takes its output to channel 1.
- The black probe is the trigger. It goes from the chip's pin PC0 to the oscilloscope's EXT input,
  with its ground clip on GND.
- The colored wires go to a USB-serial adapter ("Wire it" says where each goes). The PC talks to the
  chip through it, and it also powers the board at 3.3 V.
- The box with the screen is a Bus Pirate 6 [28]. It blinks a red LED on the board's supply, to make
  the bench noisier on purpose. The LED's long leg (the anode) goes to the board's VCC before the
  shunt, on the end the red clip holds, and its short leg to the Bus Pirate's pin IO7. The Bus
  Pirate's GND goes to the board's GND. The two are optional (see "Noise on purpose: the LED").

The drawing shows how these parts join, from the chip's current to the screen:

![Our pickup's bench, drawn](docs/img/setup_lessons.png)

#### Our pickup

In the bench photos the pickup is the small block under the amplifier's input, where the white case
of its transformer, a T1-1T-X65+, and its SMA connector show. Its 100 nF capacitor and its own 10 Ω
shunt sit in epoxy on the side of that case where the transformer's pins come out. The pickup takes
R1's place, which on our third board has receptacles, small sockets that take a part's leads. One
wire of the pickup goes into R1's receptacle on the side of the T.VCC test point, which joins the
chip's VCC pin, and a red wire brings the board's VCC from JP2's pin 1, on R1's supply side, to a
red clip on the pickup's other wire. The current into the chip's VCC pin then goes through the shunt
in the epoxy. The two wires can swap places; that turns the trace over, and either way works. We
soldered it by hand as a rough prototype, to use until rfsnitch's own printed circuit board arrives.

To put it in:

1. Unplug all the USB cables ("Wire it").
2. Take every jumper off JP2. A jumper is a small plastic cap that joins two pins: on JP2's pins 1
   and 2 one shorts the shunt, and on pins 2 and 4 one puts the chip's supply on X1 and X2, the
   board's own SMA connectors ("Build the board"). Then take the shunt out of R1's place. On the
   multimeter's ohms range, find the receptacle there that reads close to 0 Ω to the T.VCC test
   point, and plug one wire of the pickup into it.
3. Find JP2's pin 1: of JP2's pins, only pin 1 reads close to 0 Ω to R1's other receptacle, which
   stays empty. Put the red wire on it, and the red clip on the pickup's other wire.
4. Screw the amplifier onto the transformer's SMA connector, never onto X1 or X2; ours sits on SMA
   adapters screwed between the two, as the photos below show. Put its coax cable on channel 1,
   through the 50 Ω terminator ("Wire it"), with the adapters, the amplifier and the cable away from
   the red clip and the board.
5. Check that R1's empty receptacle reads about 10 Ω to T.VCC: the red wire and the pickup's shunt.
   Any other reading means a wire in the wrong place or a fault in the pickup.
6. Check that neither R1's empty receptacle nor T.VCC reads close to 0 Ω to the shell of the
   transformer's SMA connector. That shell becomes the oscilloscope's ground, so a reading near 0 Ω
   there is a short circuit, from something that touches the shell or from a fault inside the
   pickup: find it before you plug anything in.
7. Plug the USB cables back in. With the firmware running, the multimeter on DC volts and its black
   lead on GND, T.VCC should read 3.0 V or more ("The probes" says what to do if it reads less).

To take it out, unplug all the USB cables, unscrew the amplifier from the transformer's SMA
connector, take the red wire off JP2 and the pickup out of R1's place, and put a shunt back there:
with R1's place empty, AVCC keeps the supply and VCC has none ("Plug-in shunts").

Connect the amplifier only to the transformer's SMA connector: with a jumper on JP2's pins 2 and 4,
X1 and X2 carry the chip's supply. Keep the transformer's SMA connector, the SMA adapters screwed
between it and the amplifier, and the amplifier from touching the board and the red clip, which
carries the board's VCC. Their metal shells and the amplifier's ground become the oscilloscope's
ground, and the secondary, a coil of about 0.2 Ω ("The coil"), joins the connector's center pin to
its shell, so any of them on a point but GND makes a short circuit ("A ground clip on anything but
GND makes a short circuit").

<p align="center">
  <img src="docs/img/pickup_plugged_in.jpg" height="340" alt="Our plug-in pickup on the board">
  <img src="docs/img/pickup_plugged_in_drawn.png" height="340" alt="How it plugs in, drawn">
</p>
<p align="center">
  <img src="docs/img/pickup_epoxy.jpg" height="300" alt="Our plug-in pickup in its epoxy">
  <img src="docs/img/pickup_epoxy_drawn.png" height="300" alt="The plug-in pickup, drawn">
</p>

At the top, the pickup on our third board, the amplifier above it, and the red clip on one of its
wires. Below, the pickup off the board. Its drawing shows the transformer as its core and its two
coils; the epoxy covers the shunt, the capacitor and the joints. It puts the capacitor on the
supply's side of the primary. We did not note which side ours has: the parts list of "What the
pickup needs" lets it go on either side, and says what C0G means. Move the pickup only to another
low-voltage board, at 3.3 V or 5 V and powered through a USB port of a PC, straight or through a USB
hub, as ours is, never to one inside anything that plugs into a wall socket ("A differential probe,
and the pickup", "Good habits"). Check that board as "Probes on a board you did not build" says
before the trigger probe goes on. There its own shunt must be the only path from the supply to each
VCC pin of the chip, and the capacitors between it and the chip come off, as "The usual changes"
says. Its 10 Ω drops 10 mV for each mA the chip draws, so check the chip's VCC with the pickup in
place.

An earlier pickup, on another Notduino of ours with a 10 Ω shunt at R1, shows the same parts with
no epoxy. Its shunt is the blue resistor at R1. Thin wires join the shunt's two ends to the
transformer, the white block in an eight-pin socket; the two positions at the socket's notched end
stay unused.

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

The two photos under it show that earlier pickup out of the board, from the side and from below. The
100 nF C0G capacitor is the pale part across the socket. One end is on pin 4, of the primary, and
the other on the wire to the shunt. Nothing on the primary's side, pins 4 and 6, the capacitor and
the wires to the shunt, may touch the secondary's side, pins 1, 2 and 3 and the transformer's SMA
connector: pin 2 joins the middle of the secondary inside the transformer. The socket's legs under
pins 2 and 5, which stay unconnected, are cut short. The bottom drawing keeps the pins in their
places and simplifies the wires and the capacitor's place; its numbers are the transformer's. Seen
from above, the mark on the transformer's top that shows pin 6 sits at the end away from the notch,
on the side away from the SMA connector. The other drawings place each part by what it joins, and
none is to scale.

The photos show jumpers. On the earlier pickup's board an orange one sits on JP2's pins 2 and 4, and
a blue one by the crystal on JP8. On our third board a green one sits on JP2's pins 2 and 4 in the
top photo, and green ones sit on JP8 and JP9 in the bench photos. "Build the board" says what each
joins: with nothing plugged into the board's own SMA connectors, X1 and X2, or into its 20-pin
connector, they do nothing here, and it asks you to leave them all off.

### The SPA through the pickup

The SPA of the lessons runs through the pickup and its amplifier too, on our third board, where the
transformer is connected the other way round. With the password firmware on the chip ("Load the
firmware"), from the `rfsnitch` folder, the command is the lessons' without `--probe` and
`--low-pass`:

```
venv\Scripts\python spa.py --port COM5
```

This is a real run on the bench of "The pickup's bench", with the LED off:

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

With the LED blinking at 100 kHz, the winners stood
5.6 to 8.3 sigma above the others, against 21.0 to 33.7 with the LED off. That was still enough
at M = 1, and the password came out in 37 s; in an earlier run with the LED, the first position
needed M = 2.

If it does not work through the pickup:

- If the `auto offset` line ends with a warning that the traces span only a few codes, check the
  pickup and the amplifier's power.
- If spa.py's output mentions `a larger volts per division`, first check that the 50 Ω terminator is
  on channel 1 ("The amplifier and the 50 Ω load"), and if it is not, unplug the amplifier's USB-C
  before you put it on ("Wire it"), plug the USB-C back in, and run again. If it was on, add
  `--volts-per-div 0.5`, one step above the 0.2 that spa.py sets without `--probe`.
- If M keeps doubling, check the cables and the amplifier's power: in the runs of this README, M
  stayed at 1 or 2 through the transformer and the amplifier.

Through the pickup the lessons' figures look like this, from captures on this bench; the noise
figures with the LED blinking at 100 kHz.

![One capture of the attempt "0"](docs/img/spa_1_one_capture.png)

This is one capture while the chip checks a wrong password, "0". It swings around 0 V because only
the changes of the shunt's voltage get through, made bigger by the amplifier. Our pickup's
transformer is connected the other way round, so the bursts show as dips here, as through the probe;
the right way round they would show as peaks. That changes nothing for the SPA: it only compares
traces with each other.

![Noise: the LED on the same supply](docs/img/spa_2_noise.png)

The top trace is the noisiest of 64 captures with the LED blinking. The middle one is the average of
the 64. The bottom one is the top minus the middle: what is left is the noise. The top two look
alike, because the noise is small next to the chip's bursts; the bottom one shows it alone. Every
5 µs the noise steps up or down by about 45 mV at the oscilloscope: that is the LED switching.
The LED and the chip share the board's supply, so the trace moves each time the LED switches.

The LED does not know when the chip works, so its steps fall at a different place in each capture,
while the chip's pattern stays at the same place. Each capture with the LED was 32 mV to 37 mV rms
away from the average, 13 mV to 24 mV with the LED off, and the noise left in the average of the 64
was about 4 mV rms.

The LED blinks 100,000 times a second, so it steps every 5 µs and stays put in between: that is
slow. So a filter can take away the slow part and keep the fast part.

![The filter on the same capture](docs/img/spa_3_filter.png)

The steps are gone. The short spikes at each switch are fast, so the filter keeps them. After
the filter, each capture with the LED was 20 mV to 27 mV rms away from the average, instead of
32 mV to 37 mV.

Leave `--low-pass` off with the pickup and its amplifier: there it gained little on our bench. In
four runs with it and four without, half of them with the LED blinking, spa.py took as many captures
with it as without it, 259 without the LED and 555 with the LED blinking, and cpa.py needed about as
many, 225 to 425 with it and 225 to 300 without it (medians, counted as "How many captures" does).
On another night, one cpa.py run through the same pickup and amplifier needed a median of 250
traces, and 200 once put through the low-pass filter afterwards.

![The same edge in 16 captures](docs/img/spa_4_align.png)

In 64 captures of the same attempt, the shifts spread over 2.3 ns, with a standard deviation of 0.6
ns. Lined up, the median capture was 11.9 mV rms away from the average instead of 15.2 mV.

Through the pickup too, the right first character parts from the wrong one at the tick of 3.5 µs,
the wrong candidates stay near the reference, and each right character shows up 1.25 µs after the
one before:

![A wrong and the right first character](docs/img/spa_5_two_attempts.png)

![Each candidate minus the reference](docs/img/spa_6_subtract.png)

![The score of each candidate, first character](docs/img/spa_7_scores_first.png)

"d" scores 10.3 times the average wrong candidate: the figure divides each score by that average, so
10.3 is a ratio.

![The score of each candidate, second character](docs/img/spa_8_scores_second.png)

"dr" wins, at 11.3 times the average wrong one.

![Each right character](docs/img/spa_9_each_character.png)

### The CPA through the pickup

From the `rfsnitch` folder, with the AES firmware on the chip:

```
venv\Scripts\python cpa.py --port COM5
```

This is a real run on the bench of "The pickup's bench", with the LED off:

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

With 200 traces, chance gives the wrong guesses more correlation than with the 1,000 captures of the
figures below: the best wrong guess of each byte reached 0.34 to 0.42 here. With the LED blinking at
100 kHz, the next run found the key with 650 traces, in 110 s.

The CPA lesson's figures look like this through the pickup, from three sets of 1,000 captures on
this bench, two with the LED off and one with it blinking at 100 kHz:

![One capture of the encryption](docs/img/cpa_1_one_capture.png)

![The power follows the data](docs/img/cpa_2_power_follows_data.png)

Here 1,000 captures, at 31.53 µs: each 1 bit makes the dip about 20 mV deeper, and around the
average of their column the dots spread with a standard deviation of 19.5 mV, about as much as the
step. With the transformer connected the other way round, more current makes a deeper dip here too.

![The correlation of each guess](docs/img/cpa_3_correlation.png)

The right guess reaches -0.82 at 31.53 µs; right after the dip the trace swings back up, and there,
at 31.60 µs, the right guess reaches +0.60. It reaches -0.75 again at 50 µs. The 255 wrong guesses
stay within about 0.25 of zero, and with the 200 traces of the run above the best wrong guess of
byte 0 reached 0.40.

![The largest |r| of each guess](docs/img/cpa_4_guesses.png)

For byte 0 the right guess, 0x64, reaches 0.82, and the best wrong guess, 0x90, 0.25. The XOR before
the S-box reaches |r| = 0.965 at 8.53 µs, the guess with every bit flipped the same, and a guess one
bit away 0.70 to 0.78.

![Each byte leaks when the chip works on it](docs/img/cpa_5_each_byte.png)

The peaks run from 0.33 for byte 1 to 0.89 for byte 12. Cut at 44 µs, right after the lookups, the
same captures gave no key, even all 1,000 of them, with six bytes still wrong. Byte 1 leaks least:
with all 1,000 captures, its right guess reaches 0.33, and the best wrong guess 0.26.

![How many captures it takes](docs/img/cpa_6_how_many.png)

How many captures the attack needs depends on luck, on which captures come first. So we captured
three sets of 1,000, two with the LED off and one with it blinking at 100 kHz, and ran cpa.py's
attack on each set 20 times, each time with the captures in a new random order. Each line of the
figure is the average, over the 20 orders, of how many key bytes were right: it reaches 16 only when
every order has the whole key. Most bytes come out quickly: with 100 captures, about 15 of the 16
were right with the LED off.

For the whole key, cpa.py needed a median of 250 captures with the LED off, from 100 to 550
depending on the order. The second set needed 300, from 150 to 850, and the set with the LED
blinking 250, from 150 to 450. So these medians cannot say whether the LED slows the attack: the two
sets with the LED off differ from each other as much as from the set with the LED blinking. In both
bench runs through the pickup, byte 1, the second byte (they are counted from 0), was the last to
come out: at 200 captures with the LED off, and at 650 with the LED blinking. The 20 orders shuffle
the same 1,000 captures, so they share that set's noise: a new run brings new noise and can need
more, as the bench run with the LED blinking did, 650 against the 450 of the worst order.

The LED's noise is mostly slow, and the filter takes most of it away (see "The filter"). With the
LED blinking, a typical capture, the median one, was 38.5 mV rms away from the average before the
filter and 27.6 mV after it, against 22.4 mV and 21.1 mV with the LED off. The dashed lines are the
first set with the LED off and the set with the LED blinking, as they came, with `--raw`, which
leaves out both the alignment and the filter. With the LED blinking, the median went up to 350
captures, from 200 to 950, and at 100 captures only about 9 bytes were right instead of 14. With the
LED off, the alignment and the filter helped less: the first set needed a median of 250 against 300
with `--raw`, and the second 300 against 300. So they help most when the LED blinks. At 250 MSa/s a
sample is 4 ns. To line up, the captures moved by up to 6.3 ns in the first set with the LED off,
4.9 ns in the second and 6.6 ns with the LED blinking. The trigger edge falling between two samples
explains a shift of up to one sample, 4 ns (see "Lining up the captures"); we have not measured
where the rest comes from.

![The place of the right guess](docs/img/cpa_7_pge.png)

The figure follows the 16 key bytes in the first set with the LED off and in the set with the LED
blinking, with the captures in the order they were taken. We worked the places out every 10
captures up to 100, every 25 up to 200 and every 50 up to 1,000. With 10 captures the right guesses
are anywhere in the list: their places average 78 with the LED off, already below the 127.5 that
random guesses would average (halfway between places 0 and 255), and 130 with the LED blinking.
With few captures a place jumps around by chance, then the places fall. Byte 1 is the slowest in
both sets. With the LED off it is at 0 from 175 captures on. With the LED blinking it reaches 0 at
175, slips back to place 3 at 250, barely visible in the figure, and is at 0 again from 300 on.

### The setups side by side

The LED off, the same firmware and the same oscilloscope. The signal and noise rows are from 2.6 µs
to 8 µs, after spa.py's filter and alignment.

| | Transformer and amplifier, third board | 10X probe, first board, earlier day | 10X probe, second board |
|---|---|---|---|
| R1, the shunt | 10 Ω | 51 Ω | 51 Ω |
| R5 | 51 Ω | 51 Ω | 51 Ω |
| Supply capacitors | C2 to C7 left out | the kit's | C2 to C7 left out |
| Signal, lowest to highest | 1,120 mV at the oscilloscope | 104 mV at the probe tip | 87 mV at the probe tip |
| Noise in one capture, rms | 13.9 mV at the oscilloscope | 8.8 mV at the probe tip | 3.7 mV at the probe tip |
| Signal over noise | about 80 | about 12 | about 24 |
| SPA | M = 1: 259 captures in 37 s | M rose from 1 to 16: 4,699 captures in 666 s | M = 1: 259 captures in 38 s |
| CPA | 200 traces in 33 s | 3,000 traces in 563 s | 800 traces in 133 s |

On our third board, R1's place holds the plug-in pickup, whose own 10 Ω shunt is the 10 Ω of the R1
row ("Our pickup").

All three columns ran without `--low-pass`. The first board's is the earlier day of "What the probe
sees". On the day of the lessons the same board's signal was about 25 times its noise ("What the
probe sees"); spa.py took 555 and 407 captures without `--low-pass` and 259 with it, and cpa.py
found the key from 300 traces with it ("Run the SPA yourself", "Run the CPA yourself").

On our third board, with a 10X probe in place of the pickup, `--low-pass` made the runs much
shorter. That board, with C2 to C7 left out, ran at 8 MHz and 3.3 V, with no LED. We took its pickup
out, plugged a 10 Ω shunt into R1's receptacles ("Plug-in shunts"), and put the 10X probe on T.VCC,
with its long ground clip on the GND test point next to the RST button. We ran spa.py four times,
without the option, with it twice, then without it again, so that a change that builds up slowly on
the bench would affect the runs with and without it alike:

| Run | `--low-pass` | Captures | Time | M up to |
|---|---|---|---|---|
| 1 | no | 17,131 | 40 minutes | 64 |
| 2 | yes | 1,406 | 3.3 minutes | 8 |
| 3 | yes | 740 | 1.8 minutes | 4 |
| 4 | no | 8,843 | 21 minutes | 32 |

Set up the same way, we ran cpa.py four times with `--traces 3000 --every 3000`, so that each run
took all 3,000 traces before its one attack. Over 20 random orders of each run's traces, the key
needed these medians:

| Run | `--low-pass` | Traces | Put through the low-pass filter afterwards |
|---|---|---|---|
| 1 | no | 2,250 | 550 |
| 2 | yes | 550 | |
| 3 | yes | 350 | |
| 4 | no | 1,325 | 375 |

## At 16 MHz and 5 V, as on an Arduino UNO

An Arduino UNO runs the same chip, the ATmega328P, from 5 V at 16 MHz. To see what that changes, we
gave our third board a 16 MHz crystal and 5 V, and ran both attacks with the 16 MHz builds. Then we
put its 8 MHz crystal and 3.3 V back and ran them again, on the same board, the same night. We
measured through the coax cable from X1 with shunts of 10, 22 and 51 Ω, through a 10X probe, and
through the pickup with and without the amplifier. The LED of "Noise on purpose: the LED" was off in
every run here, and we did not try it at 5 V. The red LED lit in the photos is the board's power
LED. To fit a shunt to an UNO clone, see "An Arduino UNO clone with the ATmega328P in TQFP-32" in
"To do: real targets".

### What changes

- The crystal: a 16 MHz crystal at Q1 in place of the 8 MHz one. Desolder the old one, or fit pin
  receptacles at Q1, as on our second board ("Noise on purpose: the LED"), so that a crystal plugs
  in and out. The fuses of "A new chip" suit both: lfuse 0xFF runs the chip from a crystal of 8 MHz
  to 16 MHz, and the 22 pF at C8 and C9 stay, since 12 pF to 22 pF suit both [8].
- The supply: 5 V. At 16 MHz the chip needs 3.8 V or more ("The shunt's size"), and 3.3 V is already
  below that. First fit the 10 Ω or the 22 Ω shunt ("Plug-in shunts"): at 5 V the kit's 51 Ω takes
  too much, as the paragraph after this list says. Then, with the adapter unplugged, move the jumper
  inside its case from 3V3 to the pair next to it marked 5V ("The serial adapter"), and move it back
  the same way before you go back to 8 MHz. The adapter then feeds the board 5 V through JP4 pin 2,
  which the board prints 3V3, and its TX and DTR pins swing to 5 V too.
- The firmware: `password_16mhz.hex` and `aes_16mhz.hex`. Each build talks at 38400 baud only on the
  crystal it was made for.
- The bootloader: optiboot is built for 16 MHz and 115200 baud [19], so at 16 MHz avrdude reaches it
  at 115200, as on an Arduino UNO ("Load the firmware" has the line). With no bootloader, use the
  USBasp command of "Load the firmware" with `password_16mhz.hex`: its lfuse suits both crystals.

No pin of the chip but RESET may see more than its supply plus 0.5 V, RESET takes up to 13 V, and
AVCC must stay within 0.3 V of VCC [8]. So DTR's 5 V on RESET does no harm. But at 5 V the adapter's
TX pin, which feeds the chip's RX, can reach the 5 V of its supply pin, while the chip's VCC gets
less: R5, 51 Ω as in the kit, and the shunt both take their part. And AVCC, fed from R1's other end
("The board"), sits above VCC by what the shunt takes. At 5 V, use the 10 Ω or the 22 Ω shunt: with
51 Ω the shunt takes about 0.3 V, the data sheet's limit for AVCC (the readings below). A wire in
R5's place, as for the LED ("Noise on purpose: the LED"), gives VCC more too.

### Check the supply and the clock

Measure the supply with a multimeter set to DC volts: the oscilloscope's DC reading of the same
point moved by tenths of a volt between our runs, too much for these margins. With the adapter at 5
V and the firmware running, put the black lead on GND and the red one on JP4 pin 2, or on the
T.+3.3V test point, which is the same point, then on T.VCC, then with both leads across the shunt,
on JP2's pins 1 and 2. T.VCC must read 3.8 V or more and no more than 0.5 V below JP4 pin 2, and the
shunt under 0.3 V. If a reading fails, use a smaller shunt or put a wire in R5's place. The chip's
reset at low voltage acts only below 2.5 V to 2.9 V ("The shunt's size"), so it does not stop a chip
that gets less than 3.8 V.

The serial adapter sits in a USB hub with a power supply of its own. With the hub's first supply,
JP4 pin 2 read 4.38 V, and T.VCC 3.98 V with the 22 Ω shunt. Across that shunt the multimeter read
113.8 mV, so the chip's VCC pin took 5.2 mA at 16 MHz. With another supply on the hub, JP4 pin 2
read 5 V, and T.VCC 4.39 V with the 51 Ω shunt: 0.61 V below, so our runs with that shunt went a
little past the rule above.

A build answers at 38400 baud only on the crystal it was made for, so its answers show that build
and crystal match. optiboot is one build for both clocks, so the speed avrdude needs shows the
clock: 115200 at 16 MHz, 57600 at 8 MHz. In the SPA, each right character keeps the chip 10 ticks
longer ("The password check"): 0.625 µs at 16 MHz against 1.25 µs at 8 MHz.

![Each right character at 8 MHz and at 16 MHz](docs/img/fast_1_each_character.png)

The coax cable from X1 of "Less noise: a ground spring or a coax cable", with the 10 Ω shunt, the
same board and firmware source. Each line is one capture of a right prefix minus one capture of its
reference. Mind the scale bars: 20 mV at 8 MHz, 50 mV at 16 MHz. The first mark sits at 2.75 µs at
16 MHz, not at half of 3.5 µs, because the 16 MHz build holds its trigger pulse for 34 ticks,
2.125 µs, close to the 2.25 µs of the 8 MHz build ("The password check").

### A bigger shunt: more signal, and more noise

Through the coax cable from X1 (`--coax`), we swapped the shunt ("Plug-in shunts") and moved nothing
else. At 16 MHz we added `--volts-per-div 0.05`: at `--coax`'s 0.02 V a division, channel 1 holds
0.2 V, and the CPA's captures with the 51 Ω shunt spanned more than that over their 70 µs (the table
looks only at 2.6 µs to 8 µs). That scale also adds more of the oscilloscope's own noise, 1.1 mV rms
in each capture against 0.45 mV, so compare the noise column within each clock. The signal and noise
columns are from 2.6 µs to 8 µs, after spa.py's filter and alignment. The last column is the median,
over 20 random orders of the same 1,000 captures, of how many captures cpa.py needed for the whole
key, counted as "How many captures" does:

| | Signal, lowest to highest | Noise in one capture, rms | SPA at M = 1, sigma | CPA, captures for the key |
|---|---|---|---|---|
| 8 MHz, 3.3 V, 10 Ω | 68 mV | 1.0 mV | 7.7 to 16.1 | 250 |
| 8 MHz, 3.3 V, 22 Ω | 84 mV | 1.2 mV | 13.4 to 19.3 | 200 |
| 8 MHz, 3.3 V, 51 Ω | 102 mV | 1.4 mV | 31.3 to 41.1 | 325 |
| 16 MHz, 5 V, 10 Ω | 99 mV | 1.6 mV | 11.8 to 15.0 | 100 |
| 16 MHz, 5 V, 22 Ω | 123 mV | 1.8 mV | 18.9 to 28.3 | 150 |
| 16 MHz, 5 V, 51 Ω | 144 mV | 2.3 mV | 24.6 to 37.3 | 150 |

At 16 MHz the CPA runs also had the 10X probe of the next part on T.VCC; we have not checked what
it changed. At both clocks the 51 Ω shunt gave the SPA 1.8 to 4.0 times the sigma of the 10 Ω one,
character by character, and did not help the CPA: with 51 Ω it needed 325 and 150 captures,
against 250 and 100 with 10 Ω.

The chip itself holds charge, like a capacitor between its VCC and GND pins: on a bare ATmega328P,
out of its board, two multimeters read 1.5 nF and 1.77 nF between pins 7 and 8. It is the capacitor
between R1 and the chip that "The board" keeps off the board, here inside the chip, where nobody
can leave it out. Each change of the chip's current splits between the shunt and that capacitor,
as in "Impedance: the pickup on the shunt", and a capacitor holds back slow changes more than fast
ones. So the slow changes go mostly through the shunt, and a bigger shunt makes them bigger. The
fast ones come mostly from the chip's own charge, and a bigger shunt makes them hardly bigger,
since little of them goes through it. Slow means here 0.5 MHz to a few MHz: slower than the ticks,
faster than what spa.py's filter takes out.

![How much more signal the 51 Ω shunt gave than the 10 Ω one](docs/img/fast_2_shunt_size.png)

The lines show that model: each shunt with a capacitor beside it, of the size that matches our
captures best, 2.2 nF at 3.3 V and 2.3 nF at 5 V. That is more than the multimeters read on a bare
chip, and we have not measured where the rest comes from: the cable and the oscilloscope's input
hang on T.VCC too, and a running chip may hold more charge than one with no power. The points start
with the band from 1 MHz to 2 MHz, where the fit starts.

The noise grew too. Below 20 MHz, band by band, the bigger shunt made the noise of one capture
about as much bigger as the signal: from 1 MHz to 2 MHz at 8 MHz, the 51 Ω shunt made the signal
about 3.8 times bigger, the figure's first point, and the noise 3.6 times. We think that noise
comes through the shunt with the chip's current, as the signal does. Above 20 MHz the noise did
not grow: there it is the oscilloscope's own and the radio's, about 0.9 mV in each capture at
8 MHz, and spa.py's score on that part alone picked out no character. The table's noise column
holds both parts, and at 10 Ω most of it is the part above 20 MHz, so its signal over noise stayed
between 60 and 72 in every row. spa.py adds up the difference at every frequency the oscilloscope
records, and the oscilloscope's 20 MHz limit only weakens what is above it, so a bigger signal
stands higher above that fixed part of the noise: that is what the 51 Ω shunt bought. Cut off above 20 MHz in software,
on the saved captures, the same captures gave the 10 Ω shunt 28 to 54 sigma at 8 MHz, and the 51 Ω
shunt 26 to 38. `--low-pass` makes a cut like that, from about 10 MHz ("The filter"). Put through
it, the same captures gave each character at least 27 sigma with the 10 Ω shunt and 24 with the
51 Ω one at 8 MHz, and 32 and 21 at 16 MHz. So through the cable, with `--low-pass`, the 10 Ω shunt
did at least as well as the 51 Ω one: there the bigger shunt helped spa.py only without it.

Below 20 MHz the CPA's right guesses had the same correlation with both shunts, band by band. Over
the whole capture the 51 Ω shunt's was lower, 0.59 against 0.64 at 8 MHz and 0.71 against 0.74 at
16 MHz. We think the bigger shunt makes the slow part, where the leak correlates least, a bigger
share of each capture.

For cpa.py, the same captures put through the low-pass filter of `--low-pass` afterwards needed as
many traces or more at 8 MHz, and as many or fewer at 16 MHz, counted as the first table counts
them:

| | 10 Ω | 22 Ω | 51 Ω |
|---|---|---|---|
| 8 MHz, without the low-pass filter | 250 | 200 | 325 |
| 8 MHz, with it, afterwards | 250 | 325 | 350 |
| 16 MHz, without the low-pass filter | 100 | 150 | 150 |
| 16 MHz, with it, afterwards | 100 | 100 | 150 |

On another night, through the cable at 8 MHz with the 10 Ω shunt, spa.py took 259 captures in each
of four runs, two with the option and two without, though its characters stood out more with it, at
22.4 to 53.2 sigma against 9.6 to 16.3. cpa.py's two runs without the option needed medians of 200
traces, and 250 once put through the low-pass filter afterwards.

### The probe's ground lead at 16 MHz

At 16 MHz the probe's ground lead, the wire from the probe to its ground clip, does more than let
the FM radio in: it loses part of the fast signal. With the 51 Ω shunt, we put a 10X probe on
T.VCC, on channel 2, next to the coax cable on channel 1, and compared its captures with the
cable's, moving only the probe's ground. The 16 MHz line is the part of the signal at the clock's
frequency, a smooth wave that rises and falls once each tick:

| The probe's ground | Its 16 MHz line, as a fraction of the cable's |
|---|---|
| The long clip on the GND point by the RST button | 0.39 |
| The long clip on the GND point by X1, its lead hanging | 0.39 |
| The same clip and point, its lead wound round the probe and taped | 0.89 |
| The long clip on a GND pin of JP2 | 0.89 |
| The ground spring on a GND pin of JP2 | 0.87 |

![The long ground lead at 16 MHz](docs/img/fast_3_ground_lead.png)

Hanging, the lead lost the same on two different GND points; wound round the probe, the same lead on
the same point gave 0.89, one run each. So the loss comes with the loop that the tip, the board and
the lead make. We think the chip's fast current, flowing round the board, makes a magnetic field
that changes at every tick, and that field makes a voltage round the loop, which acts as a coil of
one turn ("The transformer"). That voltage adds to what the probe measures, and here it worked
against the signal. A lead wound round the probe, the ground spring, or the clip on JP2's GND, next
to T.VCC, keep the loop small. With the jumper on JP2's pins 2 and 4, pins 3 and 4 carry T.VCC next
to the GND pins 5 and 6, so a clip there must touch nothing but its own pin. We did not repeat this
at 8 MHz.

![The ground lead wound round the probe](docs/img/lead_taped.jpg)

Our wound lead: round the probe's body and taped to it, its clip on the GND point by X1 at the
bottom; its probe has its tip on T.VCC.

At 16 MHz, with a probe on channel 1 and its long clip by the RST button, spa.py needed M up to 32
and 20 minutes with the 10 Ω shunt, and M up to 8 or 16 and 4 to 9 minutes with the 22 Ω shunt,
against M = 1 through the coax cable. At 16 MHz the low-pass filter of `--low-pass` keeps only 2 %
of what repeats once a tick. Yet put through it afterwards, the averages that the 20-minute run
kept with `--save` gave each character at least 65.3 sigma, against 6.5 to 18.6 as the run
printed, at the same M. The two runs with the 22 Ω shunt, put through it the same way, gave at least
7.1 and 12.1 sigma, against 7.4 and 7.7 at their lowest as they ran. We think spa.py still sees
the check in how the chip's current changes over many ticks, which is slower than the ticks. We
have not run spa.py with `--low-pass` at 16 MHz, but these numbers make it worth a try there with a
probe.

### The pickup with no amplifier

Our pickup works with no amplifier at both clocks, the LED off: the transformer's SMA straight to
channel 1 by a coax cable, through the 50 Ω terminator, at 0.02 V a division. The transformer passes
no steady voltage, so the terminator is safe here, unlike on X1:

```
venv\Scripts\python spa.py --port COM5 --volts-per-div 0.02
venv\Scripts\python cpa.py --port COM5 --volts-per-div 0.02
```

At 16 MHz the SPA found the password at M = 1 with 15.1 to 27.0 sigma, and the CPA needed a median
of 150 captures; with the amplifier, below, it needed 100 to 150. At 8 MHz: 9.1 to 16.7 sigma, and
300 captures.

With the amplifier at 16 MHz, the average of the captures spanned 2.0 V from lowest to highest,
and each capture about 2.1 V, more than the 2 V that channel 1 holds at 0.2 V a division, the
window that spa.py's `auto offset` line prints: the oscilloscope cuts off what goes past it. A
10 dB attenuator, a small SMA part that makes a signal smaller, between the transformer's SMA and
the amplifier brought the average down to 0.9 V, 2.2 times less. 10 dB is 3.2 times when both sides
are 50 Ω; the transformer's side looks into the 10 Ω shunt, and we think the amplifier's input is
not the 50 Ω its seller gives either, but we have not measured it. `--volts-per-div 0.5` makes room
too. Screw the attenuator on with the amplifier unpowered, as you do its cables ("Wire it"). With
the attenuator, at 0.2 V a division, the CPA needed a median of 150 captures; without it, at 0.5 V
a division, 100.

![The pickup, the 10 dB attenuator and the amplifier](docs/img/pickup_pad_lna.jpg)

Our plug-in pickup carries its own 10 Ω shunt: it plugs into R1's receptacle on T.VCC's side, and
the red clip brings the supply from R1's other side to that shunt; the board is out of the picture.
The attenuator is the silver part, the gold ones between it and the transformer's SMA connector are
SMA adapters, and the amplifier sits on top.

### Both clocks side by side

The same board and bench, the LED off, the SPA at M = 1 in every run of this table; the CPA
columns are medians over 20 orders, as above. At 8 MHz we used the attenuator too, to compare the
clocks; the run without it there was at 0.2 V a division:

| | 8 MHz, 3.3 V: SPA, sigma | 8 MHz: CPA, captures | 16 MHz, 5 V: SPA, sigma | 16 MHz: CPA, captures |
|---|---|---|---|---|
| Pickup, no amplifier, 10 Ω | 9.1 to 16.7 | 300 | 15.1 to 27.0 | 150 |
| Pickup, attenuator and amplifier, 10 Ω | 8.9 to 15.8 | 300 | 11.7 to 21.0 | 150 |
| Pickup and amplifier, no attenuator, 10 Ω | not run | 250 | not run | 100 |
| Coax cable from X1, 10 Ω | 7.7 to 16.1 | 250 | 11.8 to 15.0 | 100 |
| Coax cable from X1, 51 Ω | 31.3 to 41.1 | 325 | 24.6 to 37.3 | 150 |

At 5 V and 16 MHz the CPA needed about half the captures it needed at 3.3 V and 8 MHz, in every row.
Both the supply and the clock changed, so we cannot tell which of the two made the difference. With
the LED off, the pickup needed no fewer captures than the cable: the transformer helps against noise
that moves the whole supply, such as the LED's ("The transformer"). On this bench, with the LED off,
the pickup alone at 0.02 V a division did about as well as with the amplifier. With the LED blinking
we tried it only at 8 MHz, in "A differential probe: NewAE's CW501", where the CPA through it needed
a median of 375 captures against 275 with the amplifier. The run of "The SPA through the pickup",
through the amplifier with no attenuator, on another night, reached 21.0 to 33.7 sigma. On one
afternoon at 8 MHz, in "A differential probe: NewAE's CW501", the SPA with the LED off gave the
pickup alone 30.8 to 43.0 sigma, about three times the 9.1 to 16.7 that the table above got five
days before, and the pickup and its amplifier 11.0 to 19.4, one run each.

## A differential probe: NewAE's CW501

NewAE's CW501 is a differential probe ("A differential probe, and the pickup") made for shunts like
ours [32], [36]. Its two input pins plug onto JP2's pins 1 and 2, the two ends of R1, and from about
20 kHz up it sends ten times the voltage between them to the oscilloscope [32], [36]. We tried it on
two of our boards at 3.3 V and 8 MHz, with the LED of "Noise on purpose: the LED" off and blinking:
next to the 10X probe on our second board (R1 51 Ω, only C1 on its supply: "A second board, with
only C1 on its supply"), and next to the pickup on our third board. On the second board the CPA
through the CW501 needed about a third of the captures that the 10X probe needed without the
low-pass filter of "The filter". With that filter the two came close with the LED off, 250 captures
against 300, and the CW501 still needed fewer with the LED blinking, 250 against 400. The LED did
not make the CW501 need more. On the third board, the CW501 and the pickup with its amplifier needed
about the same number. The LED still reaches the CW501, as a square wave, a signal that jumps
between two levels. That is real current through R1: while the supply climbs, the chip's own charge
takes extra current through the shunt, and while it falls, less. No probe across R1 can take that
current out.

### The CW501 and its supply

![NewAE's CW501 and its CW503 supply](docs/img/diff_cw501_supply.jpg)

The small blue board is the CW501, here not yet on a target, and the red box is its supply, NewAE's
CW503. A flat cable with six wires joins them, in any of the CW503's 6-pin sockets, which share one
pinout [37]. The CW503 gives the CW501 +7.8 V and -7.8 V, and takes its own power from a micro-USB
cable or from the 5 V adapter that comes with it. Its three Power Good LEDs, for its +7.8 V, -7.8 V
and +3.3 V outputs, stay lit while those outputs are up [37]. The CW501's amplifier, an AD8129 [36],
[38], needs its supply at least 2 V above and below the voltage on the shunt [32], and +7.8 V and
-7.8 V leave plenty of room around our 3.3 V. Off the board, the CW501's red PWR LED and one of its
two green LEDs are lit; "Set its null" below puts the green one out. The silver part on its SMA
connector is an SMA saver: an adapter that stays on the connector, so that it wears out instead of
the CW501's own connector as cables go on and off.

**Power the CW503 before the board, and turn the board off before the CW503.** The AD8129 allows any
input from 0.3 V below its negative supply to 0.3 V above its positive one, and past those limits
its data sheet warns of permanent damage [38]. With the CW503 off, the CW501's supplies are not
powered and sit near 0 V, and the 3.3 V on JP2 is far outside that. So plug the CW503 in first and
wait for its Power Good LEDs, then plug the serial adapter into the PC, which powers the board. To
stop, unplug the serial adapter first, then the CW503.

The CW501's output leaves through a 49.9 Ω resistor to its SMA connector (R5 on the CW501's
schematic [36], not the board's R5). Into the oscilloscope's 1 MΩ, above about 20 kHz, the CW501
gives its full ten times. A 50 Ω terminator would share the voltage with that 49.9 Ω, half each, and
the oscilloscope would get only half: take the CW501's coax to channel 1 with no terminator. Channel
1 stays at 1X: the CW501 makes the shunt's voltage ten times bigger, where a 10X probe makes it ten
times smaller, and spa.py and cpa.py set channel 1 to 1X themselves. Once the coax is on, the metal
of the SMA connector and of the SMA saver is the oscilloscope's ground ("Every ground clip is the
same wire"): keep them off the board, as with the pickup's SMA connector ("Our pickup").

On JP2's pins 1 and 2 a jumper would short R1 ("Build the board"); the CW501 does not, since its
amplifier's inputs draw at most 2 µA as long as R1 carries less than about 0.5 V [38]. The CW501 has
a common-mode reference point, a pin that can join its ground to the board's [32]; the CW503's
converters keep the probe's ground apart from its own USB [37]. We left that pin unconnected: on our
bench the coax ties the CW501's ground to the oscilloscope's, and the trigger probe's ground clip
ties the board's GND to the oscilloscope's too.

The CW501's inputs also put a little capacitance on the circuit. To get an idea of how much, we made
a quick measurement with what we had on the bench. A signal generator fed one input through a 10 kΩ
resistor, with the other input and the generator's ground on the CW501's ground, and the CW503 on.
The resistor and the input's capacitance form a low-pass filter. We read the CW501's output with the
resistor in place and again with it shorted. The ratio of the two showed how the voltage at its
input fell as the frequency rose from 0.5 MHz to 8 MHz, and that gave about 3 pF, for the CW501 as
it comes, with its two female input pins. It was rough work, so take the 3 pF only as an
approximate figure. For comparison, the data sheet of our 10X probe, a Siglent PP215, gives it 16 pF
to 20 pF [20].

![The CW501 on JP2 of the second board, drawn](docs/img/setup_diff.png)

### Set it up

1. With the serial adapter and the CW503 unplugged, clear JP2's pins 1 and 2. If your pickup is
   wired to them, take its wires off; on our third board we took the pickup out and put the plug-in
   10 Ω shunt of "Plug-in shunts" in R1's place. Take every jumper off JP2. If the amplifier is on
   channel 1, unplug its USB-C before you take its coax off ("Wire it"), and take the 50 Ω
   terminator off channel 1.
2. Plug the CW501 onto JP2's pins 1 and 2, the row next to R1 (the photo of JP2's rows is in "Noise
   on purpose: the LED"). We put its + input on pin 2, on T.VCC's side; the other way round only
   turns the trace over.
3. Take its coax to channel 1, with no terminator, and its flat cable to the CW503.
4. Leave the trigger probe as in the lessons: its tip on T.TRIG, its ground clip on GND, its plug in
   EXT.
5. Plug in the CW503, wait for its Power Good LEDs, then plug in the serial adapter.
6. Set the null, as the next part says.

The 10X probe of the drawing, on T.VCC and channel 2, is there only to compare: the attacks through
the CW501 need only its coax on channel 1 and the trigger probe.

### Set its null

The chip takes a steady current, so R1 always carries a steady voltage. The CW501 cancels it with a
trimmer, a small adjustable resistor turned with a screwdriver, so that its output rests halfway
between its supplies and does not stick at the end of its range [32]. Setting the null means turning
that trimmer. Two green LEDs beside it show which way to turn it, and with both out the null is set
[32]:

1. Set it with everything as you will measure and the board running its firmware: NewAE asks for the
   target powered and clocked [32]. On our bench a 50 Ω terminator was still on channel 1 the first
   time, and taking it off lit a green LED again; the photos below are of that first null.
2. Turn the trimmer's screw until the lit green LED goes out; NewAE's page shows which way in a
   photo [32]. The trimmer is a multi-turn one [32], so it can take several turns before anything
   changes. If the other green LED lights up, you went past it: turn back a little. Touch only the
   screw with the screwdriver.
3. Before each run, with the chip waiting for the PC, check that both green LEDs are out, and set
   the null again if one is lit. One that blinks while the chip encrypts did no harm here: one
   blinked during our first CPA run through the CW501, and the runs after it, with the same null,
   found the key.

<p align="center">
  <img src="docs/img/diff_null_green.jpg" height="340" alt="The CW501 on JP2 with a green LED lit">
  <img src="docs/img/diff_null_trim.jpg" height="340" alt="Turning the trimmer">
  <img src="docs/img/diff_null_done.jpg" height="340" alt="Both green LEDs out">
</p>

The CW501 standing on JP2 of our second board, behind JP8 and JP9, whose labels and free pins show
in front of it: a green LED lit, then its trimmer turned with a small screwdriver, then both green
LEDs out, with the red PWR LED still on. Its SMA connector, with the SMA saver, points up, and its
flat cable runs down to the CW503.

After the null, the CW501's output averaged -0.52 V on the second board, and +0.84 V, then +0.20 V
after a second null, on the third board, where NewAE expects about 0 V [32]. spa.py and cpa.py
center the trace themselves, so in our runs that did not matter. Their first try can reach the edge
of the window, as the "samples at the lowest code" of the first line below say, and then they move
the offset and try again. This is spa.py through the CW501 on the second board, with the LED off:

```
auto offset, probe at +0 V: -1.000 to -0.288 V (-1.000 to -0.296 V at 0.05 and 99.95 %), the larger peaks negative, 1.7 times the others, 2120 samples at the lowest code
auto offset, probe at +1.08 V: -1.544 to -0.288 V (-1.360 to -0.296 V at 0.05 and 99.95 %), the larger peaks negative, 3.0 times the others
auto offset: +0.84 V, the window -1.840 to +0.152 V
position 0: 'd' at 29.1 sigma, M = 1, 5 s
position 1: 'r' at 39.1 sigma, M = 1, 5 s
position 2: '3' at 34.0 sigma, M = 1, 5 s
position 3: 'g' at 35.4 sigma, M = 1, 5 s
position 4: 'c' at 48.1 sigma, M = 1, 5 s
position 5: 'l' at 37.8 sigma, M = 1, 5 s
position 6: '4' at 49.6 sigma, M = 1, 5 s
password: dr3gcl4
259 captures in 33 s
alignment: the captures moved up to 2.10 ns, with a standard deviation of 0.65 ns
```

If it does not work through the CW501, check that channel 1 has no terminator, that the CW503's
Power Good LEDs are lit and its flat cable is in, that the CW501 sits on JP2's pins 1 and 2, and
that both green LEDs are out with the chip waiting. Apart from a run cut short when the
oscilloscope's USB connection dropped, our only failed runs through it came after a break of two and
a half hours: with everything plugged in again and the null set again, the same runs found the
password.

### The LED's mountains through the CW501

On the second board, the CW501 went on JP2 as in the drawing above, and the 10X probe of "The
probes" on T.VCC, on channel 2, so that the oscilloscope showed both at once:

<p align="center">
  <img src="docs/img/diff_bench.jpg" height="300" alt="The bench with the LED off">
  <img src="docs/img/diff_bench_led_on.jpg" height="300" alt="The bench with the LED blinking">
</p>

The bench with the LED off, left, and blinking, right. On the screen, T.VCC is the upper trace and
the CW501's output the lower one. The CW501 stands on JP2, its coax goes to channel 1 and its flat
cable to the CW503, out of the picture; the 10X probe on T.VCC goes to channel 2, and the Bus Pirate
6 that blinks the LED is on the left.

For the two screens below the oscilloscope triggered on T.VCC, on channel 2, as it fell through
3.06 V with the LED off and through 2.92 V with it blinking; the attacks trigger on EXT, as in the
lessons. Channel 1 was at DC, 1X, 0.2 V a division and an offset of +0.12 V, channel 2 at DC, 10X,
0.1 V a division and an offset of -2.75 V, the time base at 5 µs a division, with the 20 MHz limit
on both. The f in the top right corner is the oscilloscope's frequency counter, which reads the
trigger channel [10]; here it does not show the LED's 100 kHz, and we did not use it. With the LED
off, both traces are flat: T.VCC near the top, and the CW501's output a band, the chip's own fast
work:

![The LED off: both channels flat](docs/img/diff_screen_led_off.png)

With the LED blinking at 100 kHz, T.VCC shows the mountains, and the CW501's output has none: its
band steps up and down every 5 µs, with a thin spike every 10 µs, where T.VCC starts to climb.

![The LED blinking: the mountains on channel 2, steps on channel 1](docs/img/diff_screen_led_on.png)

Smoothed over 1 µs, which takes the chip's 8 MHz clock out, T.VCC climbed and fell between 2.81 V
and 2.97 V, and the CW501's output stepped between -0.45 V and -0.33 V:

![The LED blinking: T.VCC's mountains, and the CW501's square wave](docs/img/diff_1_slope.png)

The steps follow the slope of the mountains: how fast T.VCC climbs or falls. Each mountain climbs
for about 5 µs and falls for about 5 µs, so its slope stays above zero while it climbs and below
zero while it falls, close to a square wave. The chip holds charge, like a capacitor between its VCC
and GND pins ("A bigger shunt: more signal, and more noise"). For T.VCC to climb, that capacitor
must fill, and the extra charge comes in through R1, on top of the current the chip works on. When
T.VCC falls, the capacitor gives some of its charge back to the chip, and less comes in through R1.
The current that fills a capacitor is its size times how fast its voltage climbs, so the faster
T.VCC moves, the bigger that difference. Over the capture, the CW501's output follows T.VCC's slope
with a correlation of -0.91. It is negative because the CW501's + input sits on T.VCC's side, pin 2,
so more current into the chip pulls its output down; the other way round only turns the trace over,
as with the transformer ("The pickup's bench"). The CW501 gives ten times that current times R1's 51
Ω, so how far its output moves for each volt per microsecond of slope gives the chip's capacitance:
2.5 nF, close to the 2.2 nF that "A bigger shunt: more signal, and more noise" found on another
board. Below about 20 kHz the CW501 gives less than ten times [32]; with that modelled, the same
capture gives 2.2 nF to 2.3 nF, but fits it less well. That current really flows through R1, so
every probe across R1 sees it: a differential probe takes out only the common mode, what moves both
ends of R1 together ("Across the shunt with two probes and Math").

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

We ran them in turn on that bench in about an hour, with the LED off and blinking. Each CPA cell is
the median, over 20 random orders of the same captures (1,000 for the CW501, 2,000 for the 10X
probe), of how many captures cpa.py needed for the whole key, counted as "How many captures" does;
the range over the orders is in brackets. One run of the commands above stops as soon as the key
checks out, so it gives one count, like one of the 20 orders; a new run brings new noise and can
need more ("How many captures"). Our CPA runs left `--low-pass` out; the rows marked "afterwards"
put the same captures through its filter, as "A bigger shunt: more signal, and more noise" does:

| CPA on the second board, R1 51 Ω: median captures for the key | LED off | LED at 100 kHz |
|---|---|---|
| CW501 on JP2, channel 1 | 275 (200 to 450) | 250 (200 to 450) |
| CW501, `--low-pass` afterwards | 250 (150 to 550) | 250 (150 to 600) |
| 10X probe on T.VCC, channel 2 | 750 (600 to 1,000) | 900 (700 to 1,500) |
| 10X probe, `--low-pass` afterwards | 300 (200 to 400) | 400 (300 to 600) |

With the low-pass filter the 10X probe needed less than half the captures: about as many as the
CW501 with the LED off, and more with it blinking. The SPA, one run each:

| SPA on the second board, R1 51 Ω | LED off | LED at 100 kHz |
|---|---|---|
| CW501 on JP2 | M = 1: 259 captures in 33 s, 29.1 to 49.6 sigma | M = 1: 259 captures in 33 s, 13.7 to 29.3 sigma |
| 10X probe on T.VCC | M rose from 1 to 32: 7,067 captures in 859 s, about 14 minutes | M rose from 1 to 32: 8,547 captures in 1,039 s, about 17 minutes |
| 10X probe on T.VCC, `--low-pass` | M rose from 1 to 2: 481 captures in 60 s | M = 1: 259 captures in 33 s, 5.5 to 11.6 sigma |

On another day the same board gave the 10X probe M = 1 ("A second board, with only C1 on its
supply"). Its counts moved a lot from run to run. The table's runs came after we put the 10X probe
on again twice. Before that, with the LED off, one run each and no `--low-pass`, the CPA through the
10X probe needed 4,300 captures with the CW501 on JP2 and 4,100 with the CW501 off the board: the
CW501 on JP2 made no clear difference to it. After we put it on again, it needed 1,000, and a few
minutes later, with the same placement, 3,000 captures were not enough. Its long ground lead picks
up radio, and how much changes with how the lead lies and from hour to hour ("Less noise: a ground
spring or a coax cable"). The CW501 has no ground lead: its medians, two hours apart, were 250 and
275 with the LED off, and 250 and 250 with it blinking.

### Next to the pickup, on the third board

On our third board the pickup sits in R1's place with its own 10 Ω shunt, and its red wire sits on
JP2's pin 1 ("Our pickup"). So we measured the pickup first, with and without its amplifier, then
took it out to make room for the CW501: the plug-in 10 Ω shunt of "Plug-in shunts" in R1's place,
and the CW501 on JP2's pins 1 and 2. The same board, firmware and LED, within an hour. The CPA,
medians over 20 orders of 1,000 captures, 2,000 for the pickup without its amplifier:

| CPA on the third board, 10 Ω: median captures for the key | LED off | LED at 100 kHz |
|---|---|---|
| Pickup and amplifier | 275 (100 to 950) | 275 (150 to 450) |
| CW501 on the plug-in 10 Ω shunt | 275 (100 to 800) | 250 (150 to 350) |
| Pickup without its amplifier, 0.02 V a division | 225 (150 to 400) | 375 (150 to 1,300) |

The CW501 gave the same medians as on the second board, with R1 of 51 Ω. Without its amplifier, the
pickup did as well with the LED off, but the LED cost it more captures, up to 1,300 in one order.

The SPA, later that day, one run each; every run found the password at M = 1, with 259 captures in
33 s:

| SPA on the third board, 10 Ω: M = 1, sigma | LED off | LED at 100 kHz |
|---|---|---|
| CW501 on the plug-in 10 Ω shunt | 36.8 to 59.4 | 5.6 to 10.6 |
| Pickup and amplifier | 11.0 to 19.4 | 6.4 to 9.9 |
| Pickup without its amplifier, 0.02 V a division | 30.8 to 43.0 | 6.4 to 12.7 |

With the LED off, the CW501's lowest sigma, 36.8, stood above the highest through the pickup and its
amplifier, 19.4, and the pickup without its amplifier came much nearer the CW501. With the LED
blinking, all three came out alike. We have not looked into why the amplifier gave the SPA less
here; on another night the run of "The SPA through the pickup" reached 21.0 to 33.7 sigma.

### A tone on the supply, from 0.1 MHz to 30 MHz

To see how much of a moving supply reaches each one, frequency by frequency, we fed a tone, a sine
wave of one frequency, from a signal generator, a UNI-T UTG962E, into the supply between R5 and R1
of the third board. It went in through the lead below, in the LED's hole, with the LED taken out:
two 51 Ω resistors in series with a 100 nF C0G capacitor. The capacitor keeps the board's 3.3 V out
of the generator, and the resistors limit the current the generator pushes in. One frequency at a
time, with the generator set to 2 V peak to peak, we measured the tone at T.VCC with the 10X probe
on channel 2, and across the shunt with the CW501, or the pickup and its amplifier, on channel 1,
with no bandwidth limit. With the CW501 on JP2, turn the generator's output on only while the CW503
is on: the tone reaches JP2 too.

![Our lead for the generator](docs/img/diff_injector.jpg)

Our lead for the generator: two 51 Ω resistors and a 100 nF C0G capacitor, soldered in a row. In
series, their order does not matter.

![How much of a tone on the supply crosses the shunt](docs/img/diff_2_ripple.png)

The figure divides the tone across the shunt by the tone at T.VCC. Both scales are logarithmic, so
the model, the dashed line, is straight. The model is that of "A bigger shunt: more signal, and more
noise": the chip's own charge, 2.2 nF, takes a current through the 10 Ω shunt that grows in step
with the frequency f, so the tone across the shunt is 2πf × 10 Ω × 2.2 nF times the tone at T.VCC,
about 0.14 times at 1 MHz. From 0.1 MHz to 2 MHz both stayed between 0.85 and 1.13 times that line:
the transformer let through about as much of the moving supply as the differential probe, and what
both saw matches the current that the chip's charge would take, the same current that makes the
LED's square wave above. From 5 MHz to 10 MHz the curve of the pickup and its amplifier stood
2.2 to 3.5 times as high as the CW501's, above the line, while the CW501's stayed below it. We have
not found why.

Each curve divides by a fixed gain, 10 for the CW501 and 32 for the pickup and its amplifier ("The
amplifier and the 50 Ω load"), and a gain that changes with the frequency would move its curve up or
down. A second run over the same frequencies without the amplifier put the amplifier's own gain at
31 to 38 times from 0.1 MHz to 20 MHz, which moves its curve by about a fifth at most. NewAE's
typical response of the CW501 is not flat either: from 2 MHz it rises by about 1.5 dB to 30 MHz, the
end of the figure, and by about 6 dB to 90 MHz [36]. Above 15 MHz, T.VCC comes through the 10X
probe's long ground lead, which loses part of a fast signal ("The probe's ground lead at 16 MHz"),
so the right end of the figure is less sure. At 3 MHz the tone at T.VCC came out weakest, under
1 mV, so the two 3 MHz points are less sure too, and drawn hollow.

### Radio, and power-on

With the LED off and the 20 MHz limit on, in 64 captures at 0.2 V a division, the FM band, 80 MHz to
110 MHz, carried 1.8 mV rms at the CW501's output, most of it the oscilloscope's own noise at that
scale. Through the pickup, at the amplifier's output, it carried 20.8 mV, its strongest line near
the station at 87.8 MHz ("Less noise: a ground spring or a coax cable"). We did not measure either
gain at those frequencies, so we cannot say how much less radio the CW501 picks up at the shunt.

An amplifier after the CW501 would get its output at power-on, so we looked at that too. We plugged
the serial adapter in three times with the pickup without its amplifier and three times with the
CW501, each into a 50 Ω terminator on channel 1, the load an amplifier gives, and triggered on T.VCC
through the 10X probe; that terminator was for this test only. At the start of each record, 15 µs
before T.VCC crossed 1 V, it already stood at about 0.5 V to 0.8 V, so these records hold smaller
rises than the one of "What the transformer keeps away from the amplifier". The pickup moved at most
33 mV, in short spikes just before and during the rise, and averaged over 200 ns it stayed within
1 mV. The CW501's output rested at +0.26 V with the board off, spiked up to 88 mV from that level in
the same way, and then fell: by the end of the record, 55 µs after the trigger, its average over
200 ns was 19 to 42 mV below that level. We set its null with the board running, so we think it was
heading for the level it has then. We did not put an amplifier after the CW501: its output is
already ten times the voltage across the shunt, and the attacks above did not need one.

## To do: real targets

Cheap boards from the internet make good targets to practise on, and they are closer to what a real
attack meets: their chips were not built to be measured. Each needs a few changes first. We will
add them here one at a time, with what we changed and what came out.

### The usual changes

- Lift a pin or cut a track, a copper line on the board, so that the chip's VCC pins get their
  supply only through the shunt.
- Put the shunt between the board's supply and the chip's VCC pins, and the pickup across it, as on
  the Notduino ("What the pickup needs").
- Take off any capacitor between the shunt and the chip: it would give the chip the fast changes of
  its current, and those would not go through the shunt ("The board").
- If the chip then resets or gives wrong answers, give it the smallest C0G capacitor that cures it,
  from its VCC pins to GND: start at 100 pF, and go up only as far as you must. The chip already
  holds about 1.5 nF to 1.8 nF of its own, and every picofarad you add takes a little more of the
  fast changes away from the shunt ("A bigger shunt: more signal, and more noise").
- Bring out the trigger: our firmware pulses PC0, A0 on an Arduino ("The trigger").

### What to have at hand

- A kit of C0G capacitors, from a few pF to some nF.
- Thin film resistors for shunts, in several values such as 10 Ω, 22 Ω and 51 Ω ("Parts that are
  not ideal" says why thin film).
- Thin enamelled copper wire, to join lifted pins and to bridge a cut track. Its coat insulates it:
  take the coat off the ends before you solder them, by scraping, or with the iron if its coat is a
  kind that melts.
- Polyimide tape, also sold as Kapton, to cover the pad under a lifted pin. A pad is the patch of
  copper that a pin is soldered to.
- Copper tape, to make a GND point near the chip: solder it to a GND pad and check it as "Probes on
  a board you did not build" checks a GND point.
- Solder, flux, which helps the solder flow, isopropyl alcohol to clean the flux off, a fine
  soldering tip, desoldering braid to take solder off, and a needle or a scalpel blade to lift pins
  and cut tracks.
- A microscope or a strong magnifier: the pins of the TQFP-32 chip below are 0.8 mm apart [8].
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
the points, so only the measurement is left, after its own checks.

With the board's USB cable unplugged:

- Find a GND point near the chip, not on the chip's pins. The chip's data sheet gives its GND pins:
  on the UNO clone's TQFP-32, pins 3, 5 and 21, counted as its section shows [8]. With the
  multimeter on its ohms range, a test point, a pad or a header pin that reads under 1 Ω to one of
  them, and still does after a few seconds, is GND. If the ground clip cannot hold it, solder a
  short wire to it. Every clip you put on it must touch nothing else, no pin of the chip and no
  other pad [11].
- Give the probe something to hook at each pin you will measure. Never hold a probe's tip, or a
  multimeter's, on a chip's pin while the board runs: the TQFP-32's pins are 0.8 mm apart [8], and a
  tip that slips touches two of them, a short that can damage the board, and a spark there can
  damage the tip [12]. Solder a short piece of the enamelled wire, its coat off at both ends, to the
  pin, bend its free end into a small loop for the hook, clear of every other pin and pad, and tape
  the wire down next to the chip so that the probe does not pull on the pin. Or solder it to a test
  point or a pad that reads under 1 Ω to the pin.
- Look at each joint under the magnifier: no solder may join it to the next pin, and if it does,
  take the solder off with desoldering braid and the iron. Then check with the ohms range that each
  wire reads under 1 Ω to its pin, and not a few ohms to GND.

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
no port for it, install the driver of that chip's maker, as "What to install on Windows" says for
the serial adapter.

Read the chip's marking first: it must say ATMEGA328P (ATmega328P-AU is the one in TQFP-32 [8]).
With another chip, such as an ATmega328PB or an LGT8F328P, stop: its pins may do other things, and
nothing here covers them.

The pins that matter, from the data sheet's 32-pin TQFP seen from the top, pin 1 at the dot and the
others counted counter-clockwise [8]:

| Pin | What it is | What to do with it |
|---|---|---|
| 4 and 6 | VCC | Lift both off the board |
| 3, 5 and 21 | GND | Leave them |
| 18 | AVCC | Leave it on the board's 5 V |
| 23 | PC0, A0 on the board | The trigger |
| 30 and 31 | PD0 (RX) and PD1 (TX) | Leave them: the USB-serial chip talks through them |

Both VCC pins must come off: they feed the same chip, so one left on the board's 5 V would feed it
around the shunt. Work with the UNO unplugged, and keep it unplugged until the checks below pass:
with its VCC pins open, the chip would get 5 V on AVCC and on its RX pin and nothing on VCC,
against the data sheet's rule that no pin but RESET goes above VCC plus 0.5 V [8].

1. Check the count: with the multimeter, pins 4 and 6 read under 1 Ω to the 5 V pin of the board's
   header, and pins 3 and 5 under 1 Ω to a GND pin. Counted the wrong way round, the fourth and
   sixth pins would be 30 and 28.
2. Lift pins 4 and 6 off their pads, one at a time: heat the joint with a fine tip and lift the pin
   just clear of its pad, with a needle or a blade slid under it.
3. Cover the two pads with polyimide tape, so that the lifted pins cannot touch them again.
4. Join pins 4 and 6 with a short piece of enamelled wire, arched over pin 5 without touching it:
   pin 5 is GND, and a short there would put the whole 5 V across the shunt.
5. Solder a 10 Ω shunt from that wire to the board's 5 V, at a point away from the chip, such as
   the 5 V pin of the header, and the pickup across the shunt. Away from the chip, solder cannot
   reach the lifted pins or the GND pin beside them. Use no bigger shunt at 5 V: with 51 Ω the shunt
   would take AVCC past its 0.3 V limit ("At 16 MHz and 5 V, as on an Arduino UNO"). Ours sit on a
   small board of their own.
6. Leave AVCC, pin 18, on the 5 V, and the board's capacitors where they are: they are on the
   supply's side of the shunt now.

Before you plug it in, with the multimeter and the UNO unplugged:

- The wire on pins 4 and 6 to the 5 V pin: the shunt's value, and nothing lower.
- The wire to GND: not a few ohms. A few ohms means a bridge, solder that joins two pins, or the
  wire touching pin 5.
- AVCC, pin 18, to the 5 V pin: under 1 Ω.
- Pins 3 to 7: look at them under the magnifier, with no bridge between neighbours.

Then plug it in and load the firmware: the UNO's bootloader takes the 16 MHz builds over its USB at
115200 ("Load the firmware"). Ours had lost its bootloader, and the USBasp on the UNO's ISP header,
marked ICSP, wrote optiboot back, as "A new chip" says; we left the UNO's USB plugged in. If you do
the same, open the USBasp's Power target jumper first, so that only the UNO's USB feeds the board.
With the firmware running, measure in DC at the end of the wire that meets the shunt, away from the
chip: to GND it must read 3.8 V or more and no more than 0.5 V below the 5 V pin, and the shunt
under 0.3 V ("Check the supply and the clock"). Across the 10 Ω shunt, expect tens of millivolts:
our third board's chip took 5.2 mA at 16 MHz with 3.98 V on its VCC. If it reads under 1 mV, unplug
it: the wire is open, or the chip does not run. Unplug the UNO. If the header has sockets, push a
short piece of solid wire into A0 and another into a GND socket, for the hook and the clips to hold.
Then measure as "Probes on a board you did not build" says, unplug the UNO again, and put the
trigger probe's ground clip on GND, then its tip on A0, which is PC0.

We have done this once, with an earlier version of our programs and firmware, through the pickup and
the amplifier: the CPA found the key from 300 captures, and the SPA the password in 36 s at M = 1.
The same day they also found a key and a 12-character password that we had drawn at random and
nobody had seen. Next on this board: the same attacks with this repository's spa.py and cpa.py.

## References

1. NewAE Technology, "CW304 Notduino Target", ChipWhisperer documentation.
   https://chipwhisperer.readthedocs.io/en/latest/Targets/CW304%20Notduino%20Target.html
2. NewAE Technology, "SCA101 Part 2, Topic 1, Lab B: Power Analysis for Password Bypass",
   chipwhisperer-jupyter.
   https://github.com/newaetech/chipwhisperer-jupyter/blob/main/courses/sca101/Lab%202_1B%20-%20Power%20Analysis%20for%20Password%20Bypass%20(MAIN).ipynb
3. NewAE Technology, "SCA101 Part 4, Topic 2: CPA on Firmware Implementation of AES",
   chipwhisperer-jupyter.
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
   pinouts and pin descriptions, the crystal oscillator, the fuse bits, the absolute maximum
   ratings, the speed grades, the brown-out levels, the ADC's supply, the instruction set
   summary, the ordering information and the package drawings.
   https://www.microchip.com/en-us/product/ATmega328P
9. P. Kocher, J. Jaffe, B. Jun, P. Rohatgi, "Introduction to differential power analysis",
   Journal of Cryptographic Engineering 1(1), 2011, pp. 5-27, open access, section 2.
   https://doi.org/10.1007/s13389-011-0006-y (a copy is in [stuff/](stuff/))
10. Siglent, "SDS1000X-E & SDS1000X-U Digital Oscilloscope User Manual", UM0101E-E05A, July 2020:
    page III (the protective earth), page IX (the power cord and the front panel terminals), pages 6
    to 8 (compensating a probe, its ground clip on the ground terminal before its tip goes on the
    output), page 24 (the frequency counter), page 126 (Math, addition or subtraction) and page 155
    (the screen's grid of 14 by 8 divisions).
    https://www.siglent.com/wp-content/uploads/2024/08/SDS1000X-ESDS1000X-U_UserManual_UM0101E-E05A.pdf
11. Tektronix, "ABCs of Probes", primer 60W-6053-8, 2004: pages 15 and 16 (differential
    measurements), 19 and 20 (floating measurements, floating the oscilloscope) and 44 and 45
    (safety).
12. J. van Woudenberg, C. O'Flynn, "The Hardware Hacking Handbook: Breaking Embedded Security with
    Hardware Attacks", No Starch Press, November 2021: chapter 2 (Digital Oscilloscope).
    https://nostarch.com/hardwarehacking
13. T. Fischl, USBasp, and its Readme.
    https://www.fischl.de/usbasp/ and https://www.fischl.de/usbasp/Readme.txt
14. Siglent, SDS1000X-E series digital oscilloscopes.
    https://www.siglent.com/int/products-overview/sds1000x-e/
15. AVRDUDE. https://github.com/avrdudes/avrdude
16. Zadig. https://zadig.akeo.ie/
17. GCC (avr-gcc) and AVR-LibC. https://gcc.gnu.org/ and https://github.com/avrdudes/avr-libc
18. FTDI, "VCP Drivers". https://ftdichip.com/drivers/vcp-drivers/
19. Arduino, ArduinoCore-avr, release 1.8.8: bootloaders/optiboot/optiboot_atmega328.hex
    (optiboot, under the GNU General Public License).
    https://github.com/arduino/ArduinoCore-avr/blob/1.8.8/bootloaders/optiboot/optiboot_atmega328.hex
20. Siglent, "SIGLENT Series Probe" data sheet: the PP215 on page 2. A copy at a distributor:
    https://www.welectron.com/mediafiles/datasheets/siglent/Siglent_Probe_Datasheet-Web.pdf
21. NewAE Technology, "Capture" overview, ChipWhisperer documentation.
    https://chipwhisperer.readthedocs.io/en/latest/Capture/overview.html
22. National Institute of Standards and Technology, "Advanced Encryption Standard (AES)", FIPS
    197-upd1, 2001, updated May 9, 2023. https://doi.org/10.6028/NIST.FIPS.197-upd1 (a copy is
    in [stuff/](stuff/))
23. J. Daemen, V. Rijmen, "AES Proposal: Rijndael", document version 2, AES algorithm submission,
    September 1999, section 5.1.
    https://csrc.nist.gov/csrc/media/projects/cryptographic-standards-and-guidelines/documents/aes-development/rijndael-ammended.pdf
24. National Institute of Standards and Technology, Cryptographic Algorithm Validation Program:
    L. E. Bassham III, "The Advanced Encryption Standard Algorithm Validation Suite (AESAVS)",
    2002, and the AES Known Answer Test vectors, KAT_AES.zip.
    https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/block-ciphers
25. PyCryptodome. https://www.pycryptodome.org/
26. J. L. Massey, "Guessing and Entropy", Proceedings of the 1994 IEEE International Symposium on
    Information Theory, Trondheim, Norway, June 1994, p. 204.
    https://doi.org/10.1109/ISIT.1994.394764
27. F.-X. Standaert, T. G. Malkin, M. Yung, "A Unified Framework for the Analysis of Side-Channel
    Key Recovery Attacks", Advances in Cryptology, EUROCRYPT 2009, LNCS 5479, Springer, 2009,
    pp. 443-461, section 3.1. https://doi.org/10.1007/978-3-642-01001-9_26 (extended version:
    https://eprint.iacr.org/2006/139)
28. Bus Pirate, "Hardware Design, 6 REV 2" and the command reference.
    https://docs.buspirate.com/docs/hardware/bp6rev2/hardware/ and
    https://docs.buspirate.com/docs/command-reference/
29. Mill-Max, catalog page 165: pin receptacles for 0.015 in to 0.025 in pins, series 0132.
    https://www.mill-max.com/sites/default/files/external/catalog/2021-02/153-201.pdf
30. ITU-R, Recommendation BS.450-4, "Transmission standards for FM sound broadcasting at VHF",
    October 2019: the deviation, the pre-emphasis and the stereo pilot.
    https://www.itu.int/rec/R-REC-BS.450-4-201910-I/en
31. Mini-Circuits, "Plug-In RF Transformer T1-1T-X65+", data sheet, REV. C.
    https://www.minicircuits.com/pdfs/T1-1T-X65+.pdf
32. NewAE Technology, "CW501 Differential Probe", ChipWhisperer documentation.
    https://chipwhisperer.readthedocs.io/en/latest/Tools/CW501%20Differential%20Probe.html
33. Murata, "Why does acoustic noise occur in ceramic capacitors, and does this have any effect on
    reliability?", Capacitors FAQ.
    https://www.murata.com/en-us/support/faqs/capacitor/ceramiccapacitor/char/0020
34. Murata, "What is the difference in the features and applications between the high dielectric
    type (X5R/X6S/X7R etc.) and the temperature compensating type (COG/U2J etc.)?", Capacitors FAQ.
    https://www.murata.com/en-us/support/faqs/capacitor/ceramiccapacitor/char/0017
35. Panasonic Industry, "Thin Film vs. Thick Film Resistors: An Engineer's Complete Guide", 2026.
    https://industrial.panasonic.com/sa/ds/ss/technical/b29
36. NewAE Technology, "Simple Differential Probe" (NAE-DIFFPROBE), product datasheet NAE-HPROBE-15,
    last updated 2018-02-13: pages 1 and 2 (its features, usage and power), page 3 (its schematic)
    and page 4 (its typical bandwidth).
    https://media.newae.com/datasheets/NAE-DIFFPROBE_datasheet.pdf
37. NewAE Technology, "CW503 Probe Power Supply", ChipWhisperer documentation.
    https://chipwhisperer.readthedocs.io/en/latest/Tools/CW503%20Probe%20Power%20Supply.html
38. Analog Devices, "AD8129/AD8130 Low Cost 270 MHz Differential Receiver Amplifiers", data sheet,
    Rev. C: pages 4, 6 and 8 (the input bias current) and table 4 (the absolute maximum ratings).
    https://www.analog.com/media/en/technical-documentation/data-sheets/AD8129_8130.pdf

To read more:

- S. Mangard, E. Oswald, T. Popp, "Power Analysis Attacks: Revealing the Secrets of Smart
  Cards", Springer, 2007: chapter 5 for SPA, chapter 3 for the power models and chapter 6 for
  CPA. https://doi.org/10.1007/978-0-387-38162-6

spa.py and cpa.py are built on NumPy, PyVISA and PyVISA-py, PyUSB, libusb, libusb-package and
pySerial.
