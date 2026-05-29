### Summary
Icarus Verilog fails to apply a declaration-time initial value to a flop output, leaving it as unknown (X) until the first clock edge.

### Description
1. Observed Behavior: In a D flip-flop triggered on the negedge of a clock, the output register is declared with an initial value of 0. Under VCS, the output is 0 at time zero as expected. Under Icarus Verilog, the output remains unknown (X) before the first negedge, indicating the initial value is not being applied at time zero.

2. Verilog Feature: SystemVerilog variable initialization at declaration (e.g., reg/logic q = 0;) combined with an edge-triggered procedural assignment (always @(negedge clk) q <= d;).

3. Phase Analysis: VVP Runtime Execution. The issue likely arises from the runtime’s scheduling/initialization of declaration-time initial values not being applied before event processing, leading to X until the first clock edge.

### Testcase (Verilog)
```verilog
module top;
    logic clk = 1'b1;
    logic d   = 1'b1;
    logic q   = 1'b0; // expected to be 0 before any clock edge

    always @(negedge clk) q <= d;

    initial begin
        #1 $display("t=%0t, before first negedge, q=%b (expected 0)", $time, q);
        #9 clk = 1'b0; // first negedge at t=10
        #1 $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]