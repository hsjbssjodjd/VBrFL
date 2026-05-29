### Summary
Verilator’s --waiver-output generates waiver entries for warnings already silenced by inline “verilator lint_off” comments, instead of only including warnings actually emitted in the current run.

### Description
1. Observed Behavior: When generating a waiver file with --waiver-output, Verilator includes entries for UNUSEDSIGNAL warnings that were already suppressed by inline lint_off comments. These warnings were not printed during the run, yet they appear in the waiver output, causing permanently ignored lints to be added to the waiver file.
2. Verilog Feature: Unused signal declarations (wire/reg) combined with Verilator-specific inline waiver comments (“verilator lint_off” / “lint_on”).
3. Phase Analysis: Elaboration (front-end lint analysis and warning reporting during compilation).

### Testcase (Verilog)
```verilog
module top;
    // verilator lint_off UNUSEDSIGNAL
    wire x0;  // Unused, warning suppressed inline
    // verilator lint_on UNUSEDSIGNAL
endmodule
```

### Affected_Files (C/C++)
[]