### Summary
Disabling the EOFNEWLINE warning via a lint_off -rule directive in .vlt lint configuration files does not take effect.

### Description
1. Observed Behavior: Adding a directive in a .vlt file to disable the EOFNEWLINE warning (lint_off -rule EOFNEWLINE) does not suppress the warning; Verilator continues to report EOFNEWLINE violations.
2. Verilog Feature: This involves Verilator’s lint control mechanisms (.vlt lint configuration files and lint_off -rule directives) targeting the EOFNEWLINE rule (end-of-file newline formatting of Verilog source files), not a specific Verilog syntax construct.
3. Phase Analysis: Parsing (front-end linting/config processing during source ingestion).

### Testcase (Verilog)
```verilog
module top;
endmodule
```

### Affected_Files (C/C++)
[]