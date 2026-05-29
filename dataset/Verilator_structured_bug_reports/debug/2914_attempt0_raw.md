### Summary
Verilator generates incorrect reset code for two-dimensional associative arrays, causing a C++ compilation error during constructor variable reset.

### Description
1. Observed Behavior: When compiling a design that declares a two-dimensional associative array, Verilator emits C++ code in the _ctor_var_reset function that assigns a 32-bit value to the outer associative array object. This leads to a C++ compilation error: no match for operator= between a VlAssocArray<...> and an IData. The emitted code uses acc_arry.atDefault() = VL_RAND_RESET_I(32); but should invoke a second atDefault() for the inner dimension (acc_arry.atDefault().atDefault()).
2. Verilog Feature: SystemVerilog two-dimensional associative arrays (associative arrays of associative arrays).
3. Phase Analysis: Elaboration/code generation phase (C++ emission), not runtime; the error occurs during host C++ compilation of the generated code, not during parsing or execution.

### Testcase (Verilog)
```verilog
module top;
  logic [31:0] acc_arry [logic [31:0]][logic [63:0]];
  initial begin
    acc_arry[5][9] = 32'd9;
  end
endmodule
```

### Affected_Files (C/C++)
["Vtop_top__Slow.cpp", "src/V3EmitC.cpp"]