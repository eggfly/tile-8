# TILE-8

**One tile. One game console.**

TILE-8 is a fantasy console implemented in silicon. Its first chip,
codenamed Solo, fits in one 1x1 tile on Tiny Tapeout IHP27a.
It runs CHIP-8, SUPER-CHIP and XO-CHIP programs using one external
23LC1024 SRAM. The chip drives a four-color VGA display and a one-bit
audio output. The SRAM needs a fresh image at power-up. The design has
been tested in simulation and still needs hardware validation.

[3D layout](https://eggfly.github.io/tile-8/) | [Pinout and startup](docs/info.md) | [Simulation](test/README.md) |
[RTL](src/project.v) | [Microcode](firmware.py)

## Build the chip

The functional tests compile `src/project.v`. The GDS workflow reads
`src/tile8_sg13cmos5l.v` through `info.yaml`. This clock-gated netlist
uses IHP SG13CMOS5L standard cells mapped from the same RTL. Compile
only one of these files at a time because both define the same top module.

Set `PDK_ROOT` to the directory containing `ihp-sg13cmos5l`. The reference
mapping used Yosys 0.53 (`53c22ab7c`) and IHP-Open-PDK `04d45a1`.
The script uses `yowasp-yosys` by default. Set `YOSYS` to override it.

- Run `tools/map.sh --check` to reproduce the netlist and compare it byte for byte.
- After editing the RTL, run `tools/map.sh` and commit the updated netlist with it.

## Load a program

Run these commands from the repository root with your own ROM and font file.

```sh
python3 firmware.py
python3 loader/image.py game.ch8 game.bin --font font.bin --ticks 15
python3 loader/test.py
```

The first command creates a 128 KiB boot image. The second adds the ROM
and a font file containing 80 bytes of small glyphs followed by 160 bytes
of large glyphs. The program starts at `0x200`, the two display planes at
`0x10000` and the microcode at `0x1E000`.

The last command checks the loading sequence with a mock SRAM.
`loader/preload.py` uses a MicroPython-style SPI interface. Configure the
pins and the bus release callback for your board. The repository omits
third-party games, the PDK and local build artifacts.

## Performance limits

At 25.2 MHz, VGA refreshes at 60 Hz. Instruction fetches, display data and
audio share the serial bus. Complex updates can take more than one video
frame, slowing the game and its timers. The tests cover startup, key input,
drawing, output signals and SRAM transfers. Full gameplay and board timing
still need separate testing.
