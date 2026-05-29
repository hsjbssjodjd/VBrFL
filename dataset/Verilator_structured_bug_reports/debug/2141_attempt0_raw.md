### Summary
Verilator incorrectly emits a WIDTH warning when comparing a SystemVerilog int with a narrower sized parameter using the < operator, causing lint to fail; warnings should only occur if the constant value cannot fit the target width.

### Description
- Observed Behavior: Running verilator --lint-only on code that compares an int loop index against a 2-bit sized parameter triggers a WIDTH warning: “Operator LT expects 32 bits on the RHS, but RHS's VARREF 'PARM' generates 2 bits.” The tool then exits due to the warning.
- Verilog Feature: SystemVerilog int type, explicitly sized parameter (parameter [N:0]), comparison operator (<) within a for loop.
- Phase Analysis: Elaboration and type/width checking during compilation (not runtime), where expression widths are analyzed and diagnostics are produced.

### Testcase (Verilog)
```verilog
module top;
    parameter [1:0] PARM = 3;

    initial begin
        for (int i = 0; i < PARM; i++) $display(i);
    end
endmodule
```

### Affected_Files (C/C++)
[]