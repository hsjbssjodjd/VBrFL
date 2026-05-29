### Summary
Including SystemC’s systemc.h when using Verilator causes global namespace pollution (sc_core and sc_dt imported), leading to ambiguous symbol resolution in larger C++ projects.

### Description
1. Observed Behavior: When integrating Verilator-generated SystemC models into larger C++ projects (e.g., SystemC-UVM), including systemc.h introduces using-directives that import sc_core and sc_dt into the global namespace. This results in ambiguous symbol resolution and name collisions during C++ compilation.
2. Verilog Feature: None; the issue stems from SystemC integration rather than a specific Verilog construct.
3. Phase Analysis: Elaboration — the problem manifests during C++ code generation/integration and compilation of the Verilated SystemC model, not during Verilog parsing or runtime execution.

### Testcase (Verilog)
```verilog
module top;
endmodule
```

### Affected_Files (C/C++)
[]