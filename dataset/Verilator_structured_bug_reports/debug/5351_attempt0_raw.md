### Summary
Using verilator_config lint_off -match suppresses error diagnostics (not just warnings), leading to an internal crash during lint-only analysis.

### Description
1. Observed Behavior:
- When a verilator_config file uses `lint_off -match "*"`, Verilator suppresses errors such as undefined identifiers that should remain fatal. With the error suppressed, Verilator subsequently reports an internal fault instead of a proper diagnostic.
- Expected: a clear error like "Can't find definition of variable: 'ENUMITEM'".
- Actual: "Verilator internal fault, sorry. Suggest trying --debug --gdbbt".

2. Verilog Feature:
- System task $readmemh used with an undefined identifier as the target memory variable.
- Identifier/name resolution for variables in an initial block.

3. Phase Analysis:
- Elaboration (semantic analysis/lint checking). The failure occurs during lint-only analysis after parsing, when name resolution detects an undefined symbol; suppression of error diagnostics leads to an inconsistent state and an internal fault.

### Testcase (Verilog)
```verilog
module top;
    initial $readmemh("file.memh", ENUMITEM);  // ENUMITEM is undefined
endmodule
```

### Affected_Files (C/C++)
[]