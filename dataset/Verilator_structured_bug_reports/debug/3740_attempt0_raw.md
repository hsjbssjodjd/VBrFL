### Summary
Verilator crashes with an internal fault during lint when a variable is both procedurally and continuously assigned.

### Description
1. Observed Behavior: Running verilator --lint-only on the provided SystemVerilog code causes an internal fault, reporting “Broken link in node” and aborting, rather than producing a normal diagnostic.
2. Verilog Feature: A logic variable is assigned in a procedural initial block and also driven by a continuous assign (illegal multiple drivers on the same variable).
3. Phase Analysis: RTL Optimization. The debug output indicates the failure occurs during the DFG optimization and subsequent broken-link checking (V3Ast/V3Broken passes), not during parsing or elaboration.

### Testcase (Verilog)
```verilog
module top;
    logic a, b;
    initial a = 1'b0;
    assign a = b;
endmodule
```

### Affected_Files (C/C++)
["V3Ast.cpp", "V3Broken.cpp", "V3AstNodes.cpp"]