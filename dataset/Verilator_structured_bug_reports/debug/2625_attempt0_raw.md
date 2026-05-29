### Summary
Verilator incorrectly reports range/width errors inside code branches that are statically unreachable due to parameter-constant conditions.

### Description
1. Observed Behavior:
   - When a module parameter (e.g., AXIS_PCIE_DATA_WIDTH) is set such that a conditional branch is unreachable, Verilator still emits errors for expressions within that dead branch. Reported errors include:
     - “Range extract has backward bit ordering” for slices like [63:96] derived from [AXIS_PCIE_DATA_WIDTH-1:96] when the parameter equals 64.
     - Errors about extracting more bits than the signal width on similarly unreachable lines.
   - These diagnostics should be suppressed because the code is not reachable given the parameter value.

2. Verilog Feature:
   - Parameter-controlled constant conditions (if with a constant/parameter expression leading to dead code).
   - Part-select/bit-slice ranges (e.g., [MSB:LSB]) where evaluation of indices depends on parameters.

3. Phase Analysis:
   - Elaboration: The issue occurs during elaboration/constant folding and static analysis, where width and range checks are performed before (or without properly gating by) dead-code elimination of parameter-constant branches.

4. Additional Notes:
   - No parser or runtime behavior is implicated; this is a compile-time static checking problem.

### Testcase (Verilog)
```verilog
module top;
    parameter integer AXIS_PCIE_DATA_WIDTH = 64;

    reg  [127:0] m_axis_cc_tdata_int;
    reg  [127:0] shift_axi_rdata;

    always @* begin
        if (AXIS_PCIE_DATA_WIDTH == 64) begin
            // This branch is taken; else branch is unreachable.
            m_axis_cc_tdata_int = 128'h0;
        end else begin
            // Unreachable with AXIS_PCIE_DATA_WIDTH == 64
            // Verilator erroneously reports backward bit ordering on [63:96].
            m_axis_cc_tdata_int[AXIS_PCIE_DATA_WIDTH-1:96] = shift_axi_rdata[AXIS_PCIE_DATA_WIDTH-1:96];
        end
    end
endmodule
```

### Affected_Files (C/C++)
[]