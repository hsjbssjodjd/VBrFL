### Summary
Executing $fatal during simulation causes an abort with core dump, does not run final blocks, and is incorrectly limited by +verilator+error+limit.

### Description
1. Observed Behavior: When $fatal is invoked, the simulation prints a fatal/error message, aborts with a core dump, and does not execute the final block. Additionally, the +verilator+error+limit option affects $fatal, allowing the simulation to continue past a fatal, which is unexpected. Similarly, $error does not lead to execution of final blocks.
2. Verilog Feature: SystemVerilog system tasks $fatal and $error; final blocks; expected $finish semantics per LRM 20.10.
3. Phase Analysis: VVP Runtime Execution (simulation runtime behavior of the generated model).

### Testcase (Verilog)
```verilog
module m;
  final $display("final");
  initial begin
    #3;
    $fatal("Timeout");
  end
endmodule
```

### Affected_Files (C/C++)
[]