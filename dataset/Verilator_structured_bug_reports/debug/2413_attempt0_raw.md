### Summary
Indexed part-select with a base expression multiplied by a power of two is incorrectly constant-folded to a shift, causing wrong width handling and incorrect selection results.

### Description
- Observed Behavior:
  - Verilator emits a width warning: "Bit extraction of var[63:0] requires 6 bit index, not 3 bits."
  - When suppressing the warning, the wire `c` always equals the least-significant 8 bits of `a` (a[7:0]) instead of selecting based on `b*8`. This indicates the base index is incorrectly treated as 0 due to width truncation from the optimization.
- Verilog Feature:
  - Indexed part-select using the `[base +: width]` syntax with a base expression `b * 8` (multiplication by a power of two), which is being optimized to a shift `b << 3`.
- Phase Analysis:
  - RTL Optimization phase (compile-time constant folding/width evaluation). Specifically, the transformation of multiplication to shift and subsequent width handling occurs during optimization, not parsing or runtime.

### Testcase (Verilog)
```verilog
module top;
    reg [63:0] a;
    reg [2:0]  b;
    wire [7:0] c = a[b * 8 +: 8];
endmodule
```

### Affected_Files (C/C++)
["src/V3WidthSel.cpp", "src/V3Const.cpp"]