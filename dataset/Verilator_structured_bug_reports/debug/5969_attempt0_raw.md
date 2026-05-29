### Summary
Verilator crashes with an internal error during compilation/elaboration when bit-selecting a 4-state constant/vector (containing X bits), reproducible only with the -fno-expand option and multiple source files.

### Description
1. Observed Behavior:
   - Verilator reports an internal error: V3Number.cpp:975: toUQuad with 4-state 32'bxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx0, pointing at a bit-select expression like assign out51 = _0539_[0];.
   - The issue is triggered when compiling both the DUT and testbench together and using the -fno-expand option. Without this option or without combining the files, the build completes.

2. Verilog Feature:
   - 4-state logic constants/vectors containing X bits, with a constant bit-select (e.g., vec[0]) on such a 4-state value.
   - Specifically, a 32-bit literal with many X bits and a defined LSB (e.g., 32'bxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx0), then bit-selecting one bit.

3. Phase Analysis:
   - The failure occurs during compilation/elaboration, specifically within constant evaluation/number handling in RTL optimization (not during runtime simulation). The internal error arises in V3Number::toUQuad when handling a 4-state constant during bit-select optimization.

### Testcase (Verilog)
```verilog
module top;
    // 32-bit 4-state constant with many Xs and LSB = 0
    localparam [31:0] C = 32'bxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx0;
    wire out51;
    // Bit-select from a 4-state constant triggers the issue
    assign out51 = C[0];
endmodule
```

### Affected_Files (C/C++)
["V3Number.cpp"]