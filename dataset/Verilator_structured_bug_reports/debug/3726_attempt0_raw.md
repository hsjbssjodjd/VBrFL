### Summary
Verilator crashes with an internal error due to a width mismatch during optimization when evaluating a conditional operator with unsized constants combined with a logical AND.

### Description
1. Observed Behavior: Running Verilator (including with --lint-only) on the provided Verilog triggers an internal error: “Width mismatch” at V3DfgPeephole.cpp:1387, pointing at the ternary expression with unsized constants.
2. Verilog Feature: Conditional operator (?:) using unsized numeric literals (0 and 1), followed by a logical AND (&&) and assignment to a 1-bit wire.
3. Phase Analysis: RTL Optimization (specifically the DFG peephole optimization pass), after parsing and elaboration. The error arises during width propagation/optimization in V3DfgPeephole.

### Testcase (Verilog)
```verilog
module top;
    wire cond;
    assign cond = 1'b1;
    wire tmp_out;
    assign tmp_out = (cond ? 0 : 1) && 1;
endmodule
```

### Affected_Files (C/C++)
["V3DfgPeephole.cpp"]