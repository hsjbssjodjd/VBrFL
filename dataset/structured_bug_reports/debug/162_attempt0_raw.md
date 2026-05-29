### Summary
Compiling a very wide bus with a conditional assignment to 'z triggers an assertion failure in the ivl compiler (StringHeap).

### Description
1. Observed Behavior: The compiler terminates with an assertion failure: Expression (len+1) <= HEAPCELL in libmisc/StringHeap.cc line 48, indicating a string allocation limit was exceeded during compilation.
2. Verilog Feature: Parameterized extremely wide vector widths combined with a conditional operator that assigns a high‑impedance literal ('z) to the bus (tri-state assignment), causing the 'z to be context-sized to the bus width.
3. Phase Analysis: Elaboration. The crash occurs during ivl compilation (not vvp execution), likely while sizing and constructing a very large constant string representation for the 'z value.

### Testcase (Verilog)
```verilog
module top;
    localparam MEMSIZE = 1 << 16;
    wire [MEMSIZE-1:0] q;
    reg  [MEMSIZE-1:0] q_buf;
    wire output_enable;
    assign q = output_enable ? q_buf : 1'bz;
endmodule
```

### Affected_Files (C/C++)
["libmisc/StringHeap.cc"]