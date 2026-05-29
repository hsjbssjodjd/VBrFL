### Summary
Overriding a /*verilator public*/ parameter using the -G command-line option prevents Verilator from generating the header that exposes the parameter value.

### Description
1. Observed Behavior: When a parameter marked with the Verilator directive /*verilator public*/ is overridden via the -Gparameter=value command-line option, Verilator no longer generates the associated header file that exposes the parameter value. This causes the set of generated files to vary depending on whether -G is used, breaking testbench workflows that rely on the public parameter header.
2. Verilog Feature: Parameter declarations with the Verilator-specific comment directive /*verilator public*/ and command-line parameter override using -G.
3. Phase Analysis: Elaboration (code generation phase) — the issue arises during generation of output headers based on parameter values and public directives, not during parsing or runtime simulation.

### Testcase (Verilog)
```verilog
module top;
    parameter integer /*verilator public*/ P = 42;
endmodule
```

### Affected_Files (C/C++)
[]