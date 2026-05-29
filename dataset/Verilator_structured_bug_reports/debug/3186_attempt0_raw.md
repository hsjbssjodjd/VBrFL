### Summary
Verilator incorrectly rejects localparam initializers that use a slice selection of a constant unpacked array, reporting that the slice cannot be converted to a constant.

### Description
1. Observed Behavior: When initializing a localparam with a slice of a constant unpacked array (e.g., A3[1:0] or A3[2:1]), Verilator emits an error: "Expecting expression to be constant, but can't convert a SLICESEL to constant." Full-range slices or slices from arrays whose total size matches the target appear to work, but non-full slices from larger arrays are rejected as non-constant.
2. Verilog Feature: SystemVerilog unpacked array slice selectors used within constant expressions/localparam initializations.
3. Phase Analysis: Elaboration phase (constant evaluation/constant folding of expressions during compile-time).

### Testcase (Verilog)
```verilog
module top;
    localparam int unsigned A3 [2:0] = '{4,5,6};
    localparam int unsigned B [1:0] = A3[1:0];
endmodule
```

### Affected_Files (C/C++)
[]