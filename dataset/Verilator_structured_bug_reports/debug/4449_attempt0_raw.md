### Summary
Regression causes an internal emitter error ("Unknown node type reached emitter") when a SystemVerilog function contains a fork...join_none.

### Description
1. Observed Behavior: Recent changes related to fork handling introduced a regression where compiling a valid test (function_fork_valid) fails with the error "Unknown node type reached emitter." Other previously passing tests still pass.
2. Verilog Feature: SystemVerilog function containing a fork...join_none construct with parallel statements (e.g., $display calls) and a return value.
3. Phase Analysis: The failure occurs during code emission/backend handling after parsing and elaboration, best categorized as RTL Optimization.

### Testcase (Verilog)
```verilog
module top;
  function int f(int x);
    fork
      $display("a");
      $display("b");
    join_none
    return x + 1;
  endfunction

  initial begin
    $display("%0d", f(2));
  end
endmodule
```

### Affected_Files (C/C++)
[]