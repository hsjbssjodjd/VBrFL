### Summary
Verilator mis-handles variable part-selects with out-of-range bits under --x-assign unique, failing to randomize partially out-of-range bits due to the V3Unknown pass.

### Description
1. Observed Behavior: When compiling with --x-assign unique, the generated C++ masks and conditionally randomizes only when the start index exceeds the full vector width, leaving out-of-range bits within a partially valid variable part-select un-randomized (e.g., for i = 2/3/4). This results in deterministic, incorrect outputs instead of randomized values for the out-of-range portion.
2. Verilog Feature: Variable part-select using the "+:" syntax on a packed vector (e.g., p[i +: 4]).
3. Phase Analysis: RTL Optimization (specifically the V3Unknown transformation and subsequent code generation).

### Testcase (Verilog)
```verilog
module top(
  input  logic [2:0] i,
  output logic [3:0] o
);
  localparam [4:0] p = 5'h1f;
  assign o = p[i +: 4];
endmodule
```

### Affected_Files (C/C++)
[]