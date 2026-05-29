### Summary
After upgrading to Verilator 5.024/5.026, VPI hierarchy traversal fails because iterating vpiModule from the root handle returns null, indicating top-level module scopes are missing.

### Description
- Observed Behavior: In Verilator 5.022, calling vpi_iterate(vpiModule, root_handle) successfully iterated over module hierarchy. In versions 5.024 and 5.026, the same call returns nullptr, and Verilated::scopesDump no longer lists the top-level module instance scope (e.g., TOP.aes_core), only internal sub-scopes (e.g., TOP.aes_core._552_). This suggests the top-level module scopes are no longer created or exposed to VPI.
- Verilog Feature: VPI-based module hierarchy introspection (module instances and hierarchical scopes).
- Phase Analysis: Elaboration. The issue appears in the construction/exposure of hierarchical scopes during elaboration, which then causes VPI iteration over modules at runtime to return no results.

### Testcase (Verilog)
```verilog
module leaf(input logic a, output logic y);
    assign y = ~a;
endmodule

module aes_core(input logic clk, input logic in, output logic out);
    logic tmp;
    leaf u_leaf(.a(in), .y(tmp));
    assign out = tmp ^ clk;
endmodule

module top;
    logic clk, in, out;
    aes_core aes_core_inst(.clk(clk), .in(in), .out(out));
endmodule
```

### Affected_Files (C/C++)
[]