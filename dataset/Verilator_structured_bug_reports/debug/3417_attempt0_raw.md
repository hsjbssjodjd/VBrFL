### Summary
Verilator incorrectly handles the SystemVerilog size cast operator applied to an expression, issuing a width mismatch warning instead of sizing the expression’s result.

### Description
- Observed Behavior: When compiling an assignment using the SystemVerilog size (tick) operator with an arithmetic expression (e.g., 10'(b2 - b1)), Verilator emits a warning: "Operator SUB expects 10 bits on the LHS but LHS's VARREF b2 generates 6 bits." This suggests it expects the SUB result to already match the cast width, rather than casting the result after the operation.
- Verilog Feature: SystemVerilog size cast operator: <const>'(expression), which should resize the result of the expression (including sign extension for signed expressions).
- Phase Analysis: Elaboration (width inference/type checking during expression sizing), not parsing or runtime execution.

### Testcase (Verilog)
```verilog
module top(input  [5:0] b1,
           input  [5:0] b2,
           output [9:0] y);
    assign y = 10'(b2 - b1);
endmodule
```

### Affected_Files (C/C++)
[]