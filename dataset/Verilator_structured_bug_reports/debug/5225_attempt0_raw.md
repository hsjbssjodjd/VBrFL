### Summary
Verilator v5 no longer exposes the internal VPI signals __VforceEn and __VforceVal that were available in Verilator v4, breaking access needed for force/release via VPI.

### Description
1. Observed Behavior: In Verilator v4.218, the internal signals __VforceEn and __VforceVal were visible through the VPI interface, enabling external tools (e.g., cocotb) to perform force/release operations. In Verilator v5.012, these signals are no longer exposed via VPI, removing this capability.
2. Verilog Feature: VPI (PLI 2.0) interface support for force/release semantics on signals.
3. Phase Analysis: Elaboration. The issue arises in how internal signals/handles are generated and exposed to the VPI layer during model generation/elaboration, not during parsing or runtime execution.

### Testcase (Verilog)
```verilog
module dut(input clk, output reg q);
    always @(posedge clk) begin
        q <= ~q;  // Intended target for VPI force/release
    end
endmodule

module top;
    reg clk = 0;
    wire q;
    dut u_dut(.clk(clk), .q(q));
    always #1 clk = ~clk;
endmodule
```

### Affected_Files (C/C++)
["V3Force.cpp", "Verilator.cpp"]