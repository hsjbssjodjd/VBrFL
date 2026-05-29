### Summary
Forcing a hierarchical module input with force/release triggers an internal assertion (“Variable inlining should make this impossible”) in Verilator during compilation.

### Description
- Observed Behavior:
  - Verilator aborts with an internal error/assertion in V3DfgPasses.cpp (lines around 308–314): “Variable inlining should make this impossible.” This is triggered when a testbench uses force (and release) on an input port of a module instance. Earlier versions rejected this with %Error-ASSIGNIN; newer versions reach an internal assert.
- Verilog Feature:
  - SystemVerilog force/release applied hierarchically to a module input (input logic [N-1:0] ...).
- Phase Analysis:
  - RTL Optimization. The failure occurs during the DFG optimization/inlining pass (V3DfgPasses), after parsing and elaboration, and before code generation/simulation.

### Testcase (Verilog)
```verilog
module child #(parameter W = 64) (
    input logic [W-1:0] in
);
    logic [W-1:0] sink;
    always_comb sink = in;  // Ensure 'in' participates in logic
endmodule

module top;
    localparam int W = 64;
    logic [W-1:0] sig;
    child #(.W(W)) u (.in(sig));

    initial begin
        force u.in = {W{1'b1}};  // Force on a module input
        #1;
        release u.in;
    end
endmodule
```

### Affected_Files (C/C++)
["V3DfgPasses.cpp"]