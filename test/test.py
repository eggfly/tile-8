"""The same ROM, SQI emulator and pin assertions run against RTL and routed cells."""
from pathlib import Path
import runpy

import cocotb
from cocotb.triggers import FallingEdge, ReadOnly, RisingEdge, Timer


@cocotb.test()
async def boot_and_draw(dut):
    root = Path(__file__).resolve().parents[1]
    image = runpy.run_path(str(root / "firmware.py"))["M"]
    # Check key 4. A missed key traps the CPU at 0x204. Draw one lit pixel
    # at (8,4) in 64x32 mode, set ST=3 and spin until the next frame.
    program = bytes.fromhex("6204 E29E 1204 6008 6104 A220 D011 6303 F318 1212")
    image[0x200:0x200 + len(program)] = program
    image[0x220] = 0x80
    image[0x10829:0x1082B] = (24 - 1).to_bytes(2, "little")
    Path("sim_build/boot.hex").write_text(image.hex("\n") + "\n")

    dut.ui_in.value = 0x84
    await Timer(300, unit="ns")
    await FallingEdge(dut.clk)
    assert int(dut.uio_oe.value) == 0
    await Timer(1, unit="ns")
    dut.rst_n.value = 1
    await Timer(420000 * 39680, unit="ps")
    await ReadOnly()
    assert int(dut.pixels.value) == 420000
    assert int(dut.active.value) == 64
    assert int(dut.audio_edges.value) > 2
    assert int(dut.writes.value) > 0
    assert int(dut.reads.value) + int(dut.writes.value) == 13125
    dut._log.info("One VGA frame, 8x8 sprite, %s writes, %s audio transitions",
                  int(dut.writes.value), int(dut.audio_edges.value))
    await RisingEdge(dut.clk)
    dut.ena.value = 0
    await FallingEdge(dut.clk)
    assert int(dut.uio_oe.value) == 0
