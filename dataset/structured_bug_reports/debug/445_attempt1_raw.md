### Summary
SystemVerilog class constructor rejects a default function argument set to null, causing an elaboration error.

### Description
1. Observed Behavior: The compiler reports errors when a class constructor function uses null as a default value for a class-typed argument: "Class/null r-value not allowed in this context." and "Unable to evaluate null as a port default expression."
2. Verilog Feature: SystemVerilog class and constructor (function new) with a default argument value of null for a class-typed parameter.
3. Phase Analysis: Elaboration. Parsing succeeds, but the error is raised during elaboration when evaluating the default argument for the function.

### Testcase (Verilog)
```verilog
package p;
  class C;
    function new(C parent = null);
    endfunction
  endclass
endpackage

module issue_445_tb;
  import p::*;
  initial begin
    C c = new();
  end
endmodule
```

### Affected_Files (C/C++)
[]