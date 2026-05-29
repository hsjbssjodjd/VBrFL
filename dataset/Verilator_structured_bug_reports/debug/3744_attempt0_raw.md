### Summary
Simulation crashes with a segmentation fault when using pre/post-increment operators inside a delayed procedural assignment.

### Description
1. Observed Behavior: The simulator segfaults when executing a delayed (#) blocking assignment that includes either a pre-increment (++ia) or post-increment (ia++) on an integer variable.
2. Verilog Feature: Procedural timing control (delay #N) before a blocking assignment, combined with unary pre/post-increment operators (++) on int variables within an initial block.
3. Phase Analysis: VVP Runtime Execution — parsing and elaboration succeed, but the crash occurs during simulation when the delayed assignment with ++ is executed.

### Testcase (Verilog)
```verilog
module top;
  int ia, ib;
  initial begin
    ia = 0;
    #1 ib = ++ia;
    #1 ib = ia++;
    #1 $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]