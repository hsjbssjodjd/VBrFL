### Summary
Icarus Verilog emits an incorrect compile-time warning for a for-loop in an always_ff block when the loop index is a logic vector, falsely claiming the index is not used in the loop condition.

### Description
- Observed Behavior: During compilation, a warning is issued: “A for statement must use the index (i) in the condition expression to be synthesized in an always_ff process,” even though the loop condition explicitly uses the index variable (i < 9). The simulation runs and produces the expected output. Changing the loop index type from logic [4:0] to int eliminates the warning.
- Verilog Feature: SystemVerilog always_ff sequential block with a for loop whose index variable is declared as logic [N:0] and used in the loop condition; nonblocking assignments within the loop.
- Phase Analysis: Elaboration. The warning is emitted by the iverilog compiler during the compile step (before vvp execution), indicating an elaboration-time synthesizability check misidentifies usage of a logic-typed loop index in the condition.

### Testcase (Verilog)
```verilog
module top;
    logic [9:0] pipe;
    logic [4:0] i;
    logic clk;

    always_ff @(posedge clk) begin
        for (i = 0; i < 9; i++) begin
            pipe[i+1] <= pipe[i];
        end
    end
endmodule
```

### Affected_Files (C/C++)
[]