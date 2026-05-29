### Summary
Verilator triggers an internal error ("InitArray on non-array") when initializing a two-dimensional dynamic unpacked array with an array literal.

### Description
1. Observed Behavior: Compiling the provided SystemVerilog code causes Verilator to abort with an internal error message indicating "InitArray on non-array."
2. Verilog Feature: Initialization of a two-dimensional dynamic unpacked array (first dimension dynamic, second dimension fixed) using a nested array literal ('{ '{0, 0} }).
3. Phase Analysis: Elaboration. Parsing succeeds, and the failure occurs during processing of the array initializer and type handling in the elaboration/type-resolution phase.

### Testcase (Verilog)
```verilog
module test;
  int data[][2] = '{ '{0, 0} };
endmodule
```

### Affected_Files (C/C++)
[]