### Summary
Icarus Verilog crashes with a segmentation fault when compiling a Verilog‑1995 design that uses procedural continuous assign/deassign, invoked with the -S option.

### Description
1. Observed Behavior: Running iverilog with -g1995 -S on the provided design results in a segmentation fault in the ivl stage (core dumped), as shown by ltrace/strace logs. The crash occurs during the compiler pipeline after ivlpp finishes, before any VVP runtime execution.
2. Verilog Feature: Procedural continuous assignment using assign/deassign to a reg within an always block (e.g., assign out = 0; deassign out;), alongside a clocked nonblocking assignment to the same reg.
3. Phase Analysis: Elaboration (VVP assembly/code generation within ivl). The failure happens in the ivl compiler phase (post-preprocessing), not during parsing (no syntax error reported) and not at VVP Runtime Execution (since -S stops at code generation).

### Testcase (Verilog)
```verilog
module top;
    reg [7:0] out;
    reg clk, reset;

    always @(posedge clk)
        out <= out + 1;

    always @reset
        if (reset)
            assign out = 0;
        else
            deassign out;
endmodule
```

### Affected_Files (C/C++)
[]