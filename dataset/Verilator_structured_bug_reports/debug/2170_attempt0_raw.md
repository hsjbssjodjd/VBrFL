### Summary
Verilator reports an error about mixed blocking and non-blocking assignments to the same variable but does not indicate the source locations of the conflicting assignments, only the declaration.

### Description
1. Observed Behavior:
   - Verilator emits the error "%Error-BLKANDNBLK: Unsupported: Blocked and non-blocking assignments to same variable" for a specific hierarchical variable but only points to the variable’s declaration line and included file chain.
   - The diagnostic does not show where the conflicting blocking assignments occur, making it hard to locate them, especially across generate blocks and included files.

2. Verilog Feature:
   - Procedural assignments: mixing blocking (=) and non-blocking (<=) assignments to the same variable across different procedural blocks.

3. Phase Analysis:
   - Elaboration: The error arises during analysis of assignment types and drivers after parsing, when the tool determines that a variable is assigned via both blocking and non-blocking procedural assignments.

4. Additional Notes:
   - The user believes all assignments are non-blocking and requests that Verilator indicate the locations of any blocking assignments.

### Testcase (Verilog)
```verilog
module top(input logic clk);
    logic q;
    // Non-blocking assignment
    always_ff @(posedge clk) begin
        q <= 1'b1;
    end
    // Blocking assignment to the same variable
    always_comb begin
        q = 1'b0;
    end
endmodule
```

### Affected_Files (C/C++)
[]