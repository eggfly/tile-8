# TILE-8 pin-level tests

Use Python 3.11 and Icarus Verilog. Run the following commands from the
`test` directory.

```sh
python -m pip install -r requirements.txt
make clean && make
python -m cocotb_tools.check_results results.xml
```

## Gate-level simulation

Copy the top-level Verilog file from the GDS workflow's `tt_submission`
artifact to `test/gate_level_netlist.v`. Set `PDK_ROOT` to the directory
containing `ihp-sg13cmos5l`, then run the same testbench against the
routed design.

```sh
export PDK=ihp-sg13cmos5l
make clean && make GATES=yes
python -m cocotb_tools.check_results results.xml
```

## What the test checks

The testbench models sequential four-lane reads and writes to the
23LC1024 at the pins. It checks bus direction and transaction lengths.
The chip fetches microcode from SRAM and runs a diagnostic that checks
key 4, draws one logical pixel and sets the sound timer.

Over 420,000 clock cycles, the test checks one full VGA frame, including
sync, blanking and the scaled 8x8 pixel block. It also checks audio
transitions and verifies that the bidirectional pins enter the high-impedance
state during reset and when the design is deselected.
