### Summary
With --coverage enabled, Verilator generates malformed C++ in the emitted model (e.g., V<top>..._eval_static__TOP), producing lines like "0U = 0U;" where the left-hand side incorrectly resolves to a constant.

### Description
1. Observed Behavior:
   - When running Verilator with --coverage, the generated C++ contains invalid assignment statements such as "0U = 0U;" in a function like V<top>..._eval_static__TOP.
   - These lines appear where many values are initialized/assigned to 0U; in some cases, the left-hand side becomes a literal instead of a variable.
   - The issue seems design-dependent, observed in certain testbench (non-synthesizable) code; SystemVerilog interfaces are not involved.

2. Verilog Feature:
   - Code coverage instrumentation (--coverage) interacting with SystemVerilog constructs in testbench code.
   - Suspected involvement of struct assignments (possibly packed/unpacked) and aggregate/default zero assignments; parameterized or degenerate widths may be a contributing factor.

3. Phase Analysis:
   - RTL Optimization: The bug most likely occurs during the backend/code generation phase (C++ emission with coverage instrumentation), leading to an invalid LHS in the generated C++.

### Testcase (Verilog)
```verilog
module top;
    // SystemVerilog required
    localparam int W = 0;

    typedef struct packed {
        logic [W-1:0] a;  // zero-width field
        logic [3:0]   b;
    } S_t;

    S_t s;

    initial begin
        // Aggregate assignment; with coverage enabled, codegen may mishandle zero-width field,
        // leading to an invalid constant-as-LHS in emitted C++.
        s = '0;
    end
endmodule
```

### Affected_Files (C/C++)
[]