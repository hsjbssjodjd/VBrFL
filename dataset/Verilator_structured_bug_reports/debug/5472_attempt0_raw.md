### Summary
Simulation does not terminate after a SystemVerilog program block’s initial processes complete.

### Description
1. Observed Behavior: After running a simple program block containing an initial block that prints a message, the simulator continues running instead of exiting once all program block processes have finished.
2. Verilog Feature: SystemVerilog program construct (program/endprogram), including the termination semantics when all program block threads complete.
3. Phase Analysis: VVP Runtime Execution (simulation runtime behavior/scheduler), as parsing and elaboration succeed and output is produced, but the runtime fails to end the simulation when expected.

### Testcase (Verilog)
```verilog
program top;
  initial begin
    $display("hello world");
  end
endprogram
```

### Affected_Files (C/C++)
[]