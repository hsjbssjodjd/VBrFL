### Summary
Verilator crashes with an internal error in V3Number when evaluating a localparam constant expression involving real casting and $ceil.

### Description
1. Observed Behavior: The compiler aborts with an internal error: "../V3Number.cpp:2429: Number operation called with non-double argument: '64'h4018000000000000" while evaluating a localparam expression. This occurs during constant folding of a real arithmetic expression with $ceil and type casts, leading Verilator to unexpectedly treat a real value as a 64-bit hex number rather than a double.
2. Verilog Feature: SystemVerilog localparam constant expression using conditional operator (?:), real type casting (real'()), integer type casting (int'()), and the $ceil system function on real arithmetic.
3. Phase Analysis: Elaboration (constant evaluation/constant folding during compilation).

### Testcase (Verilog)
```verilog
localparam int INPUT_SIZE = 20;

module top;
  localparam int OUTPUT = ((INPUT_SIZE-14) > 0) ? int'($ceil((real'(INPUT_SIZE-14.0) / 120.0))) : 0;
endmodule
```

### Affected_Files (C/C++)
["V3Number.cpp"]