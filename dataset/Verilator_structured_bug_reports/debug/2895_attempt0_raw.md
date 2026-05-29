### Summary
Verilator crashes with an internal error in V3EmitC.cpp when emitting code for a SystemVerilog localparam array of strings initialized with an aggregate literal.

### Description
- Observed Behavior: Running Verilator (including with --lint-only) triggers an internal error: “Unknown node type reached emitter: INITITEM” at V3EmitC.cpp:1268, pointing to a declaration like localparam string REG_X[0:31] = '{"zero", ...}; in riscv_asm_pkg.sv. The tool aborts with an error.
- Verilog Feature: SystemVerilog unpacked array of strings initialized using an aggregate array literal ('{ ... }) inside a package/localparam.
- Phase Analysis: Elaboration (C++ emission). The error originates in the C++ code emitter (V3EmitC), indicating failure during code generation after successful parsing.

### Testcase (Verilog)
```verilog
package p;
  // Unpacked array of strings initialized with an aggregate literal
  localparam string REG_X [0:3] = '{"zero", "ra", "sp", "s0/fp"};
endpackage

module top;
  import p::*;
  initial begin
    $display("%s", REG_X[0]);
  end
endmodule
```

### Affected_Files (C/C++)
["V3EmitC.cpp"]