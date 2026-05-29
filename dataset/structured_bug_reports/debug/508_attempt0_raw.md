### Summary
Icarus Verilog enters an unexpected infinite zero-delay loop due to always_comb self-referential assignments causing repeated re-triggering.

### Description
1. Observed Behavior: During simulation, the design repeatedly prints "A" and "B" (ABABABA...) without stabilizing or terminating, instead of producing a single sequence (e.g., "BA" or "ABA") and finishing. Swapping the order of the always_comb blocks changes behavior to the expected single evaluation, indicating a scheduling/triggering issue.
2. Verilog Feature: SystemVerilog always_comb with blocking assignments, including a self-referential bit-select on the same variable (dout[1] = dout[0]) and another always_comb that reads that variable.
3. Phase Analysis: VVP Runtime Execution. The issue is likely in the event scheduling/delta cycle stabilization of always_comb processes, where intermediate assignments within an always_comb block (to a variable that is also read) cause premature event propagation and re-triggering, leading to an infinite loop.
4. Additional Notes: ModelSim handles the testcase without issue, suggesting Icarus-specific scheduling behavior.

### Testcase (Verilog)
```verilog
module top;
    logic [1:0] dout, data;

    initial begin
        #1;
        $finish;
    end

    always_comb begin
        $display("B");
        dout = 2'b01;
        dout[1] = dout[0];
    end

    always_comb begin
        $display("A");
        data = dout;
    end
endmodule
```

### Affected_Files (C/C++)
[]