### Summary
A continuous assignment that uses a variable (dynamic) delay with a two-tuple delay list causes an assertion failure during compilation.

### Description
1. Observed Behavior:
   - Compiling the provided Verilog triggers an assertion failure and aborts:
     ivl: vvp_scope.c:753: draw_delay: Assertion `ivl_expr_type(fall_exp) == IVL_EX_SIGNAL' failed.
   - The compiler crashes (core dumped) instead of reporting a proper diagnostic.

2. Verilog Feature:
   - Continuous assignment with delay control using a two-tuple delay list, where the first delay is a variable of type time (dynamic delay) and the second is a constant (e.g., assign #(time_var, 0) o = i;).

3. Phase Analysis:
   - The failure occurs during the Icarus Verilog compilation/code generation phase (Elaboration), specifically while generating VVP code, not during VVP runtime execution.

4. Additional Notes:
   - The assertion indicates the code generator expects the fall delay expression to be a signal (dynamic) but receives a constant, leading to the crash.

### Testcase (Verilog)
```verilog
module top(input i, output o);
    time d;
    assign #(d, 0) o = i;
    always @* d <= 0;
endmodule
```

### Affected_Files (C/C++)
["vvp_scope.c"]