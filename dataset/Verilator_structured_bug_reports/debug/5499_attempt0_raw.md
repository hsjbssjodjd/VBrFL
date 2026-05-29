### Summary
Edge-triggered always block fails to fire on a zero-time transition due to incorrect scheduling of static initialization and event handling.

### Description
1. Observed Behavior: An always @(posedge a) block does not trigger when signal a transitions from its declaration-time initialized value 0 to 1 at time 0. Consequently, the dependent signal b remains 0, whereas it should be set to 1.
2. Verilog Feature: SystemVerilog declaration-time initialization of static variables (logic a = 1'b0), event control with posedge in always blocks, and initial block execution ordering.
3. Phase Analysis: VVP Runtime Execution — the issue arises from simulation scheduling/event handling at time 0, specifically the ordering between declaration-time initialization, detection of edges, and triggering of always blocks.

### Testcase (Verilog)
```verilog
module top;
    logic a = 1'b0;
    logic b = 1'b0;

    always @(posedge a) b <= 1'b1;

    initial begin
        a = 1'b1;  // zero-time change from 0 to 1 should trigger posedge
        #1 $display("b = %b", b);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]