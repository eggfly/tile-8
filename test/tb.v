`default_nettype none
`timescale 1ns / 1ps
module tb;
  reg clk = 0, rst_n = 0, ena = 1;
  reg [7:0] ui_in = 0;
  reg [7:0] uio_in = 0;
  wire [7:0] uo_out, uio_out, uio_oe;
  tt_um_eggfly_tile8 user_project (
    .ui_in(ui_in), .uo_out(uo_out), .uio_in(uio_in),
    .uio_out(uio_out), .uio_oe(uio_oe), .ena(ena),
    .clk(clk), .rst_n(rst_n)
  );

  // Track the real four-lane bus. A transaction has two command nibbles,
  // six address nibbles and either one write byte or two dummy clocks
  // followed by two read bytes. The SRAM is preloaded before reset release.
  reg [7:0] mem [0:131071];
  wire cs_n = uio_out[5];
  wire sck = uio_out[4];
  wire [3:0] dq = uio_out[3:0];
  integer n = 0, writes = 0, reads = 0, pixels = 0;
  integer active = 0, audio_edges = 0;
  reg last_audio = 0;
  reg [7:0] cmd;
  reg [23:0] addr;
  reg [3:0] upper;
  reg [7:0] read_byte;
  always @(posedge rst_n) $readmemh("sim_build/boot.hex", mem);

  always @(posedge sck) if (rst_n && !cs_n) begin
    if (n < 8 || cmd == 2) begin
      if (uio_oe[3:0] !== 4'hf || ^dq === 1'bx) $fatal(1, "invalid SQI drive");
    end else if (uio_oe[3:0] !== 0) $fatal(1, "SQI contention");
    if (n < 2) cmd = {cmd[3:0], dq};
    else if (n < 8) addr = {addr[19:0], dq};
    else if (cmd == 2) begin
      if (n == 8) upper = dq;
      if (n == 9) begin
        mem[addr] = {upper, dq};
        writes = writes + 1;
      end
    end
    if (n == 1 && cmd != 2 && cmd != 3) $fatal(1, "bad SQI command");
    if (n == 7 && addr >= 131072) $fatal(1, "invalid address");
    n = n + 1;
  end

  always @(negedge sck) if (rst_n && !cs_n && cmd == 3 && n >= 10 && n < 14) begin
    read_byte = mem[(addr + (n-10)/2) & 17'h1ffff];
    uio_in <= #20 {4'b0, n[0] ? read_byte[3:0] : read_byte[7:4]};
  end

  always @(posedge cs_n) if (rst_n && n != 0) begin
    if (n != (cmd == 2 ? 10 : 14)) $fatal(1, "bad SQI transfer length");
    if (cmd == 3) reads = reads + 1;
    n = 0;
  end

  // Sample settled outputs at the opposite edge in RTL and gate simulation.
  integer col, row;
  reg [7:0] expected;
  always @(negedge clk) if (rst_n && ena && pixels < 420000) begin
    col = pixels % 800;
    row = pixels / 800;
    expected = 8'h88;
    if (col >= 656 && col < 752) expected[7] = 0;
    if (row >= 490 && row < 492) expected[3] = 0;
    if (col >= 128 && col < 136 && row >= 160 && row < 168)
      expected = expected | 8'h66;
    if (uo_out !== expected)
      $fatal(1, "VGA (%0d,%0d) got %h expected %h", col, row, uo_out, expected);
    if ((uo_out & 8'h77) != 0) active = active + 1;
    if (uio_oe[7:4] !== 4'hb || ^uio_out[7:4] === 1'bx)
      $fatal(1, "invalid control signals");
    if (last_audio != uio_out[7]) audio_edges = audio_edges + 1;
    last_audio = uio_out[7];
    pixels = pixels + 1;
  end
  initial begin
    $dumpfile("tb.fst");
    $dumpvars(1, tb);
    forever #19.84 clk = ~clk;
  end
endmodule
