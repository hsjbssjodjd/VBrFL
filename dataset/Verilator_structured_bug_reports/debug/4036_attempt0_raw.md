### Summary
During simulation, Verilator incorrectly prefixes SystemVerilog $info messages with "Assertion failed," mislabeling the message severity.

### Description
1. Observed Behavior: When executing the SystemVerilog $info system task, the simulator prints a log line that includes "Assertion failed," which is misleading because $info should be an informational message, not an assertion failure.
2. Verilog Feature: SystemVerilog system task $info (severity/info reporting).
3. Phase Analysis: VVP Runtime Execution

### Testcase (Verilog)
```verilog
module m;
  initial begin
    #1;
    $info("Info print");
  end
endmodule
```

### Affected_Files (C/C++)
[]