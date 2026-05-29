### Summary
An RTL optimization bug in Verilator’s const-bit-op-tree pass drops a unary NOT, causing incorrect simulation results that disappear when tracing is enabled.

### Description
1. Observed Behavior: The generated simulation produces incorrect logic values because a unary NOT operation is effectively removed during optimization. The issue is sensitive to build configuration: enabling tracing makes the problem disappear, while using various C/C++ -fno* compiler flags does not fix it.
2. Verilog Feature: Unary bitwise NOT (~) applied within an expression tree involving concatenation and bit selection (e.g., ~{const, signal}[idx]).
3. Phase Analysis: RTL Optimization. The problem most likely occurs in Verilator’s constant-bit operator tree optimization pass (const-bit-op-tree), where a NOT is erroneously eliminated or not propagated through the expression tree.

### Testcase (Verilog)
```verilog
module top;
    reg in;
    // Suspect pattern: NOT over concat, then bit-select
    wire y_bug = (~{1'b0, in})[0];  // Should equal ~in
    wire y_ref = in ^ 1'b1;         // Reference: equivalent to ~in for 1-bit

    initial begin
        in = 0; #1 if (y_bug !== y_ref) $fatal(1, "Mismatch at in=0: y_bug=%0b y_ref=%0b", y_bug, y_ref);
        in = 1; #1 if (y_bug !== y_ref) $fatal(1, "Mismatch at in=1: y_bug=%0b y_ref=%0b", y_bug, y_ref);
        $display("PASS");
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]