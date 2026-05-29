### Summary
Verilator crashes with an internal “Unknown node type” error in V3EmitCFunc when compiling a function that contains a fork...join_none (Vfork) block.

### Description
1. Observed Behavior: The build fails with an internal error during code emission: "../V3EmitCFunc.h:1292: Unknown node type reached emitter: BEGIN '__Vfork_h464803d5__0__0'". The error indicates the emitter encountered an unexpected BEGIN node, reportedly inserted by V3Sched.
2. Verilog Feature: SystemVerilog function containing a fork...join_none block (parallel processes) with $display calls.
3. Phase Analysis: RTL Optimization — specifically during scheduling/code generation, as indicated by involvement of V3Sched and V3EmitCFunc (code emission).
4. 

### Testcase (Verilog)
```verilog
module t;
  function int func(int val);
    fork
      $display("1");
      $display("2");
    join_none
    return val + 2;
  endfunction

  initial begin
    $display("%0d", func(2));
  end
endmodule
```

### Affected_Files (C/C++)
["V3EmitCFunc.h"]