### Summary
Verilator triggers an internal error (“Node not under scope”) when compiling an empty generate-for loop at optimization level -O0.

### Description
- Observed Behavior: Compiling SystemVerilog code that contains a generate-for loop with an empty body (including cases where the body is removed by a macro expansion) results in an internal error: “V3Descope.cpp:237: Node not under scope.” This reproduces with verilator -cc -O0 on versions v5.020 and later (v5.026+), while earlier versions (v4.228–v5.016) do not error.
- Verilog Feature: SystemVerilog generate-for construct using genvar, where the loop body is empty or the iteration count evaluates to zero (e.g., sva_i < 0), leading to an effectively empty elaborated generate block.
- Phase Analysis: RTL Optimization phase (during the descope AST transformation after generate elaboration), not parsing or runtime. The error originates from V3Descope, indicating a post-elaboration structural/optimization pass.

### Testcase (Verilog)
```verilog
module top;
    genvar i;
    for (i = 0; i < 0; i = i + 1) begin end
endmodule
```

### Affected_Files (C/C++)
["V3Descope.cpp"]