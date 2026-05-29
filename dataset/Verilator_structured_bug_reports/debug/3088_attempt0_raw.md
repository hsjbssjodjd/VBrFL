### Summary
Verilator incorrectly emits a LATCH warning for an always_comb block when using a SystemVerilog unique if/else chain that fully assigns the variable.

### Description
1. Observed Behavior: Running verilator --lint-only on a module with an always_comb block that uses unique if/else-if/else to assign a signal reports %Warning-LATCH, claiming not all control paths assign a value, and exits due to the warning. Removing the unique keyword suppresses the warning.
2. Verilog Feature: SystemVerilog unique decision modifier applied to an if/else-if/else statement inside an always_comb block.
3. Phase Analysis: Elaboration (static linting/combinational completeness analysis leading to latch inference); parsing succeeds, and no runtime execution is involved.

### Testcase (Verilog)
```verilog
module top;
    logic [1:0] fsm_out;
    logic [1:0] cs_if_in;
    always_comb begin
        unique if (fsm_out == 2'd1) cs_if_in = 2'd1;
        else if (fsm_out == 2'd2) cs_if_in = 2'd2;
        else cs_if_in = 2'd0;
    end
endmodule
```

### Affected_Files (C/C++)
[]