### Summary
vvp aborts with an assertion failure when simulating fork-join constructs using join_none followed by join_any.

### Description
1. Observed Behavior: Running the compiled design in vvp triggers an assertion failure in vthread.cc (“Assertion `! thr->i_am_detached' failed”) and aborts with a core dump.
2. Verilog Feature: Concurrency using fork-join, specifically join_none and join_any, in combination with tasks and delays.
3. Phase Analysis: VVP Runtime Execution.

### Testcase (Verilog)
```verilog
module test;
  task foo; #10; endtask
  initial begin
    fork
      foo();
      foo();
    join_none
    #1;
    fork
      foo();
      foo();
    join_any
  end
endmodule
```

### Affected_Files (C/C++)
["vthread.cc"]