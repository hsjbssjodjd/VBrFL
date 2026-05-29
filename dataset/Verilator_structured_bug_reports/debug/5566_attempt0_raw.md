### Summary
Verilator triggers an internal error when compiling a SystemVerilog assertion property that uses $countbits on a sampled expression.

### Description
- Observed Behavior: Compiling a property assertion containing $countbits(vec, '0) causes an internal error: “AstNode is not of expected type, but instead has type 'SAMPLED'” (from V3Ast.h:2478). In contrast, using $countones(vec) in an otherwise identical assertion compiles successfully.
- Verilog Feature: SystemVerilog Assertions (property with clocking event and disable iff) involving the system function $countbits (with a literal pattern argument). The issue involves interaction with sampled expressions in SVA.
- Phase Analysis: Elaboration. The code parses correctly, and the failure occurs during AST transformation/lowering of SVA sampled expressions and/or system function handling, before code generation (not at runtime).

### Testcase (Verilog)
```verilog
module top(input logic clk, rst, input logic [7:0] vec);
  // Triggers internal error in Verilator: unexpected 'SAMPLED' AstNode
  assert property (@(negedge clk) disable iff (rst) ($countbits(vec, '0) >= 0));
endmodule
```

### Affected_Files (C/C++)
["V3Ast.h"]