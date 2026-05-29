### Summary
Verilator triggers an internal error when compiling with tracing enabled at -O0 for a design that references a SystemVerilog interface field without inlining.

### Description
1. Observed Behavior: Compiling the provided SystemVerilog code with Verilator using the options --trace and -O0 results in an internal error (tool crash). The issue appears only when optimization is disabled (-O0), implying non-inlined handling of the interface.
2. Verilog Feature: SystemVerilog interface with a logic field, accessed via an interface instance inside a module (read and write of interface member).
3. Phase Analysis: Elaboration. The failure likely occurs during the elaboration/trace instrumentation phase where references to interface members are processed without inlining, rather than during parsing or runtime.

### Testcase (Verilog)
```verilog
interface AXI_BUS;
  logic aw_id;
endinterface

module test(input logic id_i, output logic id_o);
  AXI_BUS m_axi();
  assign m_axi.aw_id = id_i;
  assign id_o = m_axi.aw_id;
endmodule
```

### Affected_Files (C/C++)
[]