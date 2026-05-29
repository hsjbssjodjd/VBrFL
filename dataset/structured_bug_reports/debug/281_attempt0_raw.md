### Summary
Compiling SystemVerilog void functions called as statements triggers an assertion failure during elaboration.

### Description
1. Observed Behavior: When a SystemVerilog function is declared with a void return type and called as a statement, Icarus Verilog emits a warning that the function is being called as a task and then aborts with an assertion failure: "assert: elab_expr.cc:1272: failed assertion 0".
2. Verilog Feature: SystemVerilog void function declarations and calls (function void ...; ...; endfunction), with use via package/import.
3. Phase Analysis: Elaboration. The failure occurs in the ivl elaboration phase (elab_expr.cc) after preprocessing (ivlpp) and before VVP runtime.

### Testcase (Verilog)
```verilog
package p;
  int c;
  function void inc();
    c++;
  endfunction
endpackage

module top;
  import p::*;
  initial begin
    inc();
  end
endmodule
```

### Affected_Files (C/C++)
["elab_expr.cc"]