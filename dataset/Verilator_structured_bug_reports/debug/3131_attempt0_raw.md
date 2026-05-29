### Summary
An optimization removes a side-effecting $value$plusargs call when used as the condition of an empty if statement, causing incorrect simulation output.

### Description
1. Observed Behavior:
   - Running the design with +kuku=5 prints kuku=0 instead of 5.
   - When the if condition is followed by an empty statement (a bare semicolon), Verilator appears to eliminate the $value$plusargs call, so the variable 'kuku' is never updated.
   - If the if condition is followed by a non-empty statement (e.g., $display), the value is correctly picked up.

2. Verilog Feature:
   - Use of the system function $value$plusargs("kuku=%d", kuku) inside an if condition, specifically with an empty if body.
   - Reliance on side effects (writing to 'kuku') of $value$plusargs.

3. Phase Analysis:
   - RTL Optimization: The issue most likely arises during optimization (dead code elimination or conditional simplification), where the condition expression of an empty if is treated as having no side effects and is removed, incorrectly dropping the call to $value$plusargs.

4. Additional Context:
   - Reported with Verilator version 4.110.

### Testcase (Verilog)
```verilog
module top;
    int kuku;
    initial begin
        if ($value$plusargs("kuku=%d", kuku));
        $display("kuku=%0d", kuku);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
["sim_main.cpp"]