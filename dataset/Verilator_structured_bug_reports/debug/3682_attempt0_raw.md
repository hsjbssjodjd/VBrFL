### Summary
Verilator crashes with an internal error stating “non-packed has no 'width()'” when handling a SystemVerilog memory (unpacked array) declaration.

### Description
1. Observed Behavior: Verilator aborts with an internal error: “V3Dfg.h:381: non-packed has no 'width()'” pointing to a line declaring a parameterized memory (unpacked array) of packed logic elements. The process terminates when running under --debug.
2. Verilog Feature: SystemVerilog memory declaration using an unpacked array of packed logic vectors: logic [width_p-1:0] mem [els_p-1:0].
3. Phase Analysis: RTL Optimization phase (data-flow graph construction/width analysis), not parsing; the error originates from V3Dfg.h during internal analysis of widths.

### Testcase (Verilog)
```verilog
module top;
    parameter int width_p = 8;
    parameter int els_p   = 4;
    logic [width_p-1:0] mem [els_p-1:0];
endmodule
```

### Affected_Files (C/C++)
["V3Dfg.h"]