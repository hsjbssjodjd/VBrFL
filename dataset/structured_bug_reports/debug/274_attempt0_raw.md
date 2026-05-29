### Summary
Simulator returns exit code 0 when $fatal is executed, instead of a non-zero error status.

### Description
1. Observed Behavior: Running a simulation that calls $fatal terminates the simulation but returns a zero (success) process exit code; it should return a non-zero exit code to indicate failure.
2. Verilog Feature: SystemVerilog system task $fatal invoked within an initial block.
3. Phase Analysis: VVP Runtime Execution — the issue manifests at simulation runtime in the vvp engine’s handling of $fatal and process exit status.

### Testcase (Verilog)
```verilog
module top;
  initial $fatal;
endmodule
```

### Affected_Files (C/C++)
[]