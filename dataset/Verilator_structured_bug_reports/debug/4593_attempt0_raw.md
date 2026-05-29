### Summary
Verilator crashes with an internal fault when compiling a SystemVerilog clocking block that uses input/output skew delays.

### Description
1. Observed Behavior: Running Verilator on a simple SystemVerilog module triggers an “internal fault” error with no additional diagnostic stack trace, preventing compilation from completing.
2. Verilog Feature: SystemVerilog clocking block with skewed signals, specifically an output with a time delay (#1ns) and an input with a step delay (#1step) on a posedge clocking event.
3. Phase Analysis: Elaboration. The syntax is accepted, but Verilator faults internally during processing of the clocking block semantics rather than at parsing or runtime.

### Testcase (Verilog)
```verilog
module tb;
    logic clk = 0;
    logic x;
    logic y;

    always #1ns clk = ~clk;

    clocking cb @(posedge clk);
        output #1ns x;
        input  #1step y;
    endclocking
endmodule
```

### Affected_Files (C/C++)
[]