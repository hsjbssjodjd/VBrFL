### Summary
Verilator crashes with a divide-by-zero internal error in V3Const.cpp when emitting a warning for an out-of-range selection.

### Description
1. Observed Behavior: During compilation, an internal error occurs due to a divide-by-zero in V3Const.cpp when constructing a warning message for a selection index that is out of range. Specifically, the code divides by nodep->declElWidth(), which can be zero, causing a crash.
2. Verilog Feature: Bit/range selection on a vector or array where the selected indices are out of bounds (e.g., x[msb:lsb] beyond declared range).
3. Phase Analysis: RTL Optimization (constant evaluation and compile-time checks within the V3Const pass).

### Testcase (Verilog)
```verilog
module top;
    wire [7:0] x;
    wire [1:0] y = x[10:9];  // Out-of-range selection triggers warning and divide-by-zero in V3Const
endmodule
```

### Affected_Files (C/C++)
["V3Const.cpp"]