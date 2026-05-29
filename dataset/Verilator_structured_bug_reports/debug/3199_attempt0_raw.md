### Summary
Verilator hangs in an infinite loop during lint when a type parameter’s default value recursively references itself instead of resolving to an imported package typedef.

### Description
1. Observed Behavior: When compiling with --lint-only, Verilator enters an infinite recursion/hang if a module declares a type parameter with the same name as an imported package typedef and sets its default to that name (e.g., parameter type sz = sz). Instead of resolving to the package typedef or issuing a clear error, the tool recurses endlessly.
2. Verilog Feature: SystemVerilog type parameters (parameter type), package typedefs, and name resolution with import package::*.
3. Phase Analysis: Elaboration (name/type resolution of parameters and typedefs during front-end elaboration), not parsing or runtime execution.

### Testcase (Verilog)
```verilog
package types;
  typedef logic [7:0] sz;
endpackage

module top
  import types::*;
  #(parameter type sz = sz) ();  // Should resolve to types::sz or error; instead loops
endmodule
```

### Affected_Files (C/C++)
[]