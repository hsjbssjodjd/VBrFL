### Summary
When the Verilator-specific "forceable" attribute is used on a signal, the generated __VForceRd helper signal is not marked as public in the C++ output, preventing external access.

### Description
1. Observed Behavior: In the generated C++ model, the __VForceRd signal created for forceable variables is sometimes not declared public, which blocks external mechanisms (e.g., signal_deposit) from reading it and correctly implementing forced value semantics.
2. Verilog Feature: Verilator-specific attribute for external forcing of signals (e.g., “verilator forceable”).
3. Phase Analysis: RTL Optimization (code-generation/transform pass, specifically V3Force, during compilation).

### Testcase (Verilog)
```verilog
module top(input logic clk, input logic rst, input logic en, output logic [7:0] y);
    (* verilator forceable *)
    logic [7:0] a;
    always_ff @(posedge clk) begin
        if (rst) a <= 8'h00;
        else if (en) a <= a + 1;
    end
    assign y = a;
endmodule
```

### Affected_Files (C/C++)
["V3Force.cpp"]