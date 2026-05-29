### Summary
Compiling a SystemVerilog design that calls $urandom_range with a variable upper bound referencing the same variable on the assignment’s left-hand side triggers an internal compiler error (“Node has no type”).

### Description
1. Observed Behavior: Verilator fails during compilation with an internal error: “../V3Width.cpp:4734: Node has no type” when processing a statement that assigns v2 = $urandom_range(0, v2);. The error points to the width/type inference pass and aborts compilation.
2. Verilog Feature: SystemVerilog system function $urandom_range with variable bounds, specifically when the upper bound is the same variable being assigned (read on RHS, write on LHS).
3. Phase Analysis: Elaboration/RTL Optimization (width/type inference). The error originates from V3Width.cpp, indicating it occurs after parsing during width/type analysis, not during parsing or runtime.

### Testcase (Verilog)
```verilog
module top;
    int unsigned v;
    initial begin
        v = $urandom_range(0, v);
    end
endmodule
```

### Affected_Files (C/C++)
["V3Width.cpp"]