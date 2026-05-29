### Summary
Forcing both an internal register and its driven output port to different values causes the register to take the port’s forced value, indicating incorrect force semantics (regression in Verilator v5.024+).

### Description
1. Observed Behavior:
   - When both a module’s internal register (r) and an output port (out) that is continuously assigned from that register are forced to different values, the register incorrectly changes to the value forced on the output port.
   - Correct behavior (seen in v5.022) keeps r at its own forced value (0xdead) while out holds its own forced value (0xbeef). In the regression (v5.024 and master), r becomes 0xbeef, matching the forced value on out.

2. Verilog Feature:
   - SystemVerilog/Verilog hierarchical force statements applied to:
     - A reg (internal state)
     - An output port driven by a continuous assignment from that reg
   - Interaction of force semantics with continuous assignment and port connections.

3. Phase Analysis:
   - Most likely occurs during RTL Optimization, where signal aliasing/merging or net deduplication incorrectly conflates the output port and the internal register, causing a force on the port to affect the register. Parsing is successful, and the issue manifests as incorrect runtime behavior due to an incorrect optimized netlist model.

4. Additional Context:
   - Regression introduced around commit 5e1fc6e24d9c2706d9871de9bec25cebf2a95ac7.
   - Works in Verilator v5.022; fails in v5.024 and current master at time of report.

### Testcase (Verilog)
```verilog
module Top(input clk, output [15:0] out);
  reg [15:0] r;
  always @(posedge clk) r <= 16'h2A;
  assign out = r;
endmodule

module tb;
  reg clk = 0;
  wire [15:0] out;
  Top dut(.clk(clk), .out(out));

  always #1 clk = ~clk;

  initial begin
    #2;
    force dut.r = 16'hdead;
    force dut.out = 16'hbeef;
    #1;
    $display("r=%h out=%h", dut.r, dut.out);
    if (dut.r !== 16'hdead) $fatal(1, "r incorrectly took the forced value of out");
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]