### Summary
Compiling Yosys-generated Verilog for the “repwhile” test causes Icarus Verilog to crash with an assertion failure in parameter scope handling.

### Description
1. Observed Behavior:
- During compilation, repeated warnings appear: “verinum::as_long() truncated 32 bits to 31, returns 2147483647,” followed by a fatal assertion:
  ivl: t-dll.cc:542: void dll_target::make_scope_parameters(ivl_scope_t, const NetScope*): Assertion `cur_par->msb >= 0' failed.
- The compiler aborts and dumps core.

2. Verilog Feature:
- Parameter declarations with a computed vector range (e.g., parameter [W-1:0] P) where the width expression evaluates to zero or negative, leading to a parameter vector with a negative msb.
- The Yosys “repwhile” output reportedly included questionable constructs, likely triggering zero/negative-width parameter vectors.

3. Phase Analysis:
- Elaboration: The crash occurs during backend code generation while creating scope parameters (dll_target::make_scope_parameters), after parsing and constant evaluation of parameter ranges.

### Testcase (Verilog)
```verilog
module m;
    parameter W = 0;
    // This yields a parameter vector with range [-1:0], causing negative msb.
    parameter [W-1:0] P = 0;
endmodule

module testbench;
    m uut();
endmodule
```

### Affected_Files (C/C++)
["t-dll.cc"]