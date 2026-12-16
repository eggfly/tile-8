#!/usr/bin/env bash
# Map the RTL to the same IHP cells used by the single-tile floorplan.
set -euo pipefail
cd "$(dirname "$0")/.."
lib="${PDK_ROOT:?Set PDK_ROOT}/ihp-sg13cmos5l/libs.ref/sg13cmos5l_stdcell/lib/sg13cmos5l_stdcell_typ_1p20V_25C.lib"
mkdir -p work
"${YOSYS:-yowasp-yosys}" -Q -p "
  read_liberty -lib -ignore_miss_func \"$lib\"
  read_verilog -sv src/project.v
  hierarchy -check -top tt_um_eggfly_tile8
  synth -flatten -noabc -top tt_um_eggfly_tile8
  read_liberty -lib -ignore_miss_func -overwrite \"$lib\"
  clockgate -pos sg13cmos5l_lgcp_1 GATE:CLK:GCLK -min_net_size 3
  dfflibmap -liberty \"$lib\"
  abc -liberty \"$lib\" -script tools/a4.abc
  delete t:\$scopeinfo
  opt_clean
  check -assert
  stat -liberty \"$lib\"
  hilomap -singleton -hicell sg13cmos5l_tiehi L_HI -locell sg13cmos5l_tielo L_LO
  opt_clean
  write_verilog -noattr -noexpr work/tile8_sg13cmos5l.v
"
if [[ ${1:-} == --check ]]; then
  cmp work/tile8_sg13cmos5l.v src/tile8_sg13cmos5l.v
else
  cp work/tile8_sg13cmos5l.v src/tile8_sg13cmos5l.v
fi
