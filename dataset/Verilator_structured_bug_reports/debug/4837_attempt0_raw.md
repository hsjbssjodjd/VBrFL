### Summary
Verilator produces incorrect simulation results that are only corrected when both -fno-expand and -fno-const-bit-op-tree optimizations are disabled.

### Description
1. Observed Behavior: A simple design yields an incorrect runtime value when simulated with default Verilator optimizations; enabling tracing does not change the incorrect result. Disabling the expand and constant bit-operation tree optimizations (-fno-expand and -fno-const-bit-op-tree) corrects the output.

2. Verilog Feature: The issue involves expression trees with bitwise operations on vectors using constant masks, concatenation, and bit/part-selects (possibly including shifts), where optimization passes perform constant folding and expression expansion.

3. Phase Analysis: RTL Optimization. The problem is tied to mid-end optimization passes (expression expansion and constant bit-operation folding), rather than parsing, elaboration, or runtime execution.

4. Notes: Reported on Verilator 5.021 devel rev v5.020-31-g54922c036; behavior persists with tracing enabled.

### Testcase (Verilog)
```verilog
module top;
    reg [4:0] a;
    wire [7:0] t = ({3'b101, a} ^ 8'hA5) & 8'h7F;
    wire y = t[5];

    initial begin
        a = 5'b10011;
        #1 $display("y=%0d", y);
    end
endmodule
```

### Affected_Files (C/C++)
[]