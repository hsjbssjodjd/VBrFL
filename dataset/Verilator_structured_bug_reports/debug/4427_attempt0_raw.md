### Summary
Verilator’s lint-only mode incorrectly reports a used localparam inside a generate-case block as unused when referenced via a hierarchical name, causing a false-positive UNUSEDPARAM warning.

### Description
1. Observed Behavior:
   - Running Verilator in lint-only mode emits a %Warning-UNUSEDPARAM for a localparam declared inside a generate-case block, even though the localparam is used later via a hierarchical reference (BIT_COUNTER.MAX). This false-positive warning causes the process to exit with an error due to the warning being treated as fatal.

2. Verilog Feature:
   - Generate-case constructs.
   - Localparam declarations inside named generate blocks.
   - Hierarchical references to items within named generate blocks (e.g., BIT_COUNTER.MAX).
   - Parameterized module controlling generate-case selection.

3. Phase Analysis:
   - Elaboration: The issue most likely occurs during elaboration/lint analysis when resolving generate-case selections and tracking hierarchical references to localparams. The parser accepts the code, but the unused-parameter analysis fails to recognize the hierarchical use within the selected generate block.

### Testcase (Verilog)
```verilog
module dut #(parameter SAMPLE_SIZE = 24)
(
    input  [4:0] bit_counter,
    output       data_done
);
    generate
        case (SAMPLE_SIZE)
            16: begin : BIT_COUNTER
                localparam MAX = 4'd15;
            end
            24: begin : BIT_COUNTER
                localparam MAX = 5'd23;
            end
            32: begin : BIT_COUNTER
                localparam MAX = 5'd31;
            end
        endcase
    endgenerate

    assign data_done = (bit_counter >= BIT_COUNTER.MAX);
endmodule
```

### Affected_Files (C/C++)
[]