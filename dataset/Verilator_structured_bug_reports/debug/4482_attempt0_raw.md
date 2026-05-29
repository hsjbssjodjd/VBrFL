### Summary
Verilator emits an internal error during compilation when a module instance name collides with an enum enumerator name, rather than providing a clear user-facing diagnostic.

### Description
- Observed Behavior: Compiling the design results in an internal error: "AstNode is not of expected type, but instead has type 'CELL'" at the instantiation site, indicating a mismatch in AST node type due to name resolution, with no clear message about the root cause (name collision between an enum item and an instance).
- Verilog Feature: SystemVerilog enum enumerators and module instantiation identifiers, specifically an unnamed enum within a module that defines an enumerator with the same name as an instance in another module.
- Phase Analysis: Elaboration (name resolution/AST processing). The parser accepts the code, but subsequent AST/type resolution collides the instance name with the enum item, leading to an internal assertion/type mismatch.

### Testcase (Verilog)
```verilog
module CPU (input logic clk);
    S s1 (clk);
endmodule

module S (input logic clk);
    enum { s0, s1 } state;
endmodule
```

### Affected_Files (C/C++)
["V3Ast.h"]