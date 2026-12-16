## How it works

TILE-8 is a fantasy console implemented in silicon. Its first chip,
codenamed Solo, runs CHIP-8, SUPER-CHIP and XO-CHIP games on one Tiny
Tapeout tile. The hardware
fetches game instructions and executes a shared microprogram. A single
23LC1024 serial SRAM holds the microprogram, game, registers, stack, two
display planes and audio pattern. No external processor is needed to draw
sprites or scan the display after loading.

At 25.2 MHz the display is 640 by 480 at 60 Hz. The central 512 by 256 area
shows a 64 by 32 or 128 by 64 image in four colors. A 32-clock slot carries
one write byte or two read bytes at 12.6 MHz in SQI mode. The scanout and
one-bit audio engine reserve slots. The remaining bandwidth limits game
speed. A slow game update can span multiple video frames. Delay and sound
timers follow game updates. Only one key is reported at a time.

## How to test

With power off, connect the SRAM and the Tiny VGA Pmod. Hold the selected
design in reset while an external loader writes the SRAM. Start from a
cold SRAM in SPI mode. Set sequential mode, load the full 128 KiB image
and verify it. Send EQIO (0x38), then release all loader pins before
releasing reset. The SRAM is volatile. The design needs a fresh image on
a cold start.

Use a 25.2 MHz clock. Check for 31.5 kHz horizontal sync and 60 Hz vertical
sync. Drive the key code on ui[3:0], key held on ui[7] and an available
key event on ui[6]. A wait-for-key instruction samples the event level.
Leave ui[5:4] low. The repository contains an automated one-frame test
with a small diagnostic program that draws a cyan square and sets the
sound timer.

## External hardware

- Tiny VGA on the output Pmod. The output order from bit 0 is R1, G1,
  B1, vertical sync, R0, G0, B0, horizontal sync.
- 3.3 V 23LC1024 with decoupling, common ground and a pull-up on chip
  select. Connect SIO0 through SIO3 to uio[0] through uio[3], SCK to
  uio[4] and active-low CS to uio[5].
- An SPI loader for startup, a key input source and an optional buffered
  audio output circuit on uio[7]. Leave uio[6] unconnected.
