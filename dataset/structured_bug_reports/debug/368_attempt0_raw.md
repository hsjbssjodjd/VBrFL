### Summary
Running a SystemVerilog design with fork...join_any inside a task followed by disable fork causes a VVP runtime assertion failure in vthread.cc, crashing the simulator.

### Description
1. Observed Behavior:
   - The simulation compiles but crashes at runtime with an assertion failure:
     vvp: vthread.cc:3795: bool of_JOIN_DETACH(vthread_t, vvp_code_t): assertion 'thr->task_func_children.empty()' failed
   - This abort occurs when executing a task that uses fork...join_any and then disable fork to terminate remaining child processes.

2. Verilog Feature:
   - SystemVerilog concurrent process control:
     - fork...join_any within a task
     - disable fork to terminate remaining forked threads
     - Delays (#) and $display are present but not essential to the trigger.

3. Phase Analysis:
   - VVP Runtime Execution
   - The code parses and elaborates successfully; the crash occurs during execution of the generated VVP code.

### Testcase (Verilog)
```verilog
module top;
  task test_task;
    fork
      begin #1; end
      begin #10; end
    join_any
    disable fork;
  endtask

  initial test_task;
endmodule
```

### Affected_Files (C/C++)
["vthread.cc"]