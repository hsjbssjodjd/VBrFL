### Summary
Verilator reports an internal error (crash) when a module parameter has a default 4-state literal value (e.g., 1'bx).

### Description
1. Observed Behavior: Running Verilator with --lint-only on a design where a module parameter defaults to 1'bx triggers an internal error: "AstVarRef not under function" at V3Localize.cpp:184.
2. Verilog Feature: Module parameter default initialized with a 4-state literal ('x), i.e., a 4-state module parameter.
3. Phase Analysis: Elaboration (frontend AST transformation/analysis). The code parses successfully, and the error arises during Verilator’s AST processing (V3Localize pass), not at runtime.

### Testcase (Verilog)
```verilog
module a #(parameter P = 1'bx) ();
endmodule

module t;
    a u();
endmodule
```

### Affected_Files (C/C++)
["V3Localize.cpp"]