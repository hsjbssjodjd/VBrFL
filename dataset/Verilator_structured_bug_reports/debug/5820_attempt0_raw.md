### Summary
Verilator encounters an internal error during code generation when compiling an out-of-range static part-select assignment on the LHS.

### Description
1. Observed Behavior: The compiler aborts with an internal error: "%Error: Internal Error: ../V3EmitCFunc.cpp:106: Wide Op w/ no temp, perhaps missing op in V3EmitC?" when handling a continuous assignment to a vector slice that is entirely out of range. A SELRANGE warning is also produced, but the process ultimately fails with the internal error.
2. Verilog Feature: Static part-select on the left-hand side of an assignment where the selected range is outside the declared vector width (out-of-range LHS slice assignment).
3. Phase Analysis: RTL Optimization/Code Generation phase (manifests during C++ emission by V3EmitC after width-rewrite by V3Width).

### Testcase (Verilog)
```verilog
module top(
    input  wire [31:0]  foo,
    output wire [144:0] bar
);
    assign bar[159:128] = foo;
endmodule
```

### Affected_Files (C/C++)
["V3EmitCFunc.cpp"]