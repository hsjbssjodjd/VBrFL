### Summary
Verilator generates incorrect code by not resizing an expression result according to a SystemVerilog type cast, causing wrong width and values after a shift operation.

### Description
- Observed Behavior: For the expression data'(in1 << in2), Verilator emits C++ that masks the result to 1 bit (using 1U &) instead of honoring the 8-bit cast. This yields incorrect values (only the least significant bit of the shifted result), rather than the expected 8-bit value of the shift result.
- Verilog Feature: SystemVerilog type cast (type'(expr)) combined with shift operator (<<) and expression width sizing.
- Phase Analysis: Elaboration. The issue arises during expression sizing and code generation, where the cast’s target width is not applied to the computed expression, leading to an incorrect mask in the generated C++.

### Testcase (Verilog)
```verilog
module top(
    input  logic       in1,
    input  logic [1:0] in2,
    output logic [31:0] out
);
    typedef logic [7:0] data;
    assign out = data'(in1 << in2);
endmodule
```

### Affected_Files (C/C++)
["Vt.cpp"]