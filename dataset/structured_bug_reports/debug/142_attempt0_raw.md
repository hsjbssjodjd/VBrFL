### Summary
Icarus Verilog crashes with an assertion when a parameter initialized via a ternary expression references an undefined parameter, instead of reporting a proper binding error.

### Description
1. Observed Behavior:
   - Compiling a module where a parameter is defined using a ternary expression that references an undefined parameter causes an assertion failure and abort:
     - Error: "t.v:8: assert: elab_expr.cc:5688: failed assertion tru_type == fal_type"
     - The compiler aborts instead of emitting a clear diagnostic about the undefined parameter.
   - When the same undefined parameter is used without a ternary expression (e.g., parameter x = b;), a clear error is emitted: "Unable to bind parameter `b' in `test'".

2. Verilog Feature:
   - Parameter declaration and initialization using a constant expression.
   - Conditional (ternary) operator ? : within a parameter expression.
   - Handling of undefined parameter references.

3. Phase Analysis:
   - Elaboration: The failure occurs during expression elaboration/type resolution for the ternary operator in parameter initialization, as indicated by the assertion in elab_expr.cc and the nature of parameter binding.

### Testcase (Verilog)
```verilog
module top;
    parameter y = 1;
    parameter a = 0;
    //parameter b = 1; // intentionally undefined
    parameter x = y ? a : b;
endmodule
```

### Affected_Files (C/C++)
["elab_expr.cc"]