### Summary
Verilator linting fails when an -I include path causes verilated_std.sv to be included multiple times.

### Description
1. Observed Behavior: Linting with Verilator fails because verilated_std.sv is auto-included and then included again via the user’s include search path, causing a second inclusion that triggers an error (e.g., duplicate definitions).
2. Verilog Feature: SystemVerilog preprocessor include handling (`include`) and include path resolution (-I), specifically involving Verilator’s auto-included standard file verilated_std.sv.
3. Phase Analysis: Parsing (preprocessing/include resolution).

### Testcase (Verilog)
```verilog
`include "verilated_std.sv"

module top;
endmodule
```

### Affected_Files (C/C++)
[]