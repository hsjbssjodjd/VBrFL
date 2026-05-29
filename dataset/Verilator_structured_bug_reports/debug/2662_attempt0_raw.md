### Summary
Initial randomization of signal values is order-dependent, causing inconsistent and non-reproducible initial values across optimizations or design changes; signals should instead be randomized using a hash of their hierarchical names derived from a single design seed.

### Description
1. Observed Behavior: The simulator currently determines initial values for signals by repeatedly calling a random number generator. When the signal list changes due to optimization or design modifications (adding, removing, or renaming signals), the sequence of RNG calls shifts, leading to large, non-local changes in the initial values of many signals. This makes random initialization non-reproducible and sensitive to unrelated changes.
2. Verilog Feature: Random initialization of uninitialized signals/registers at time 0 (simulator option affecting initial values of regs/wires based on hierarchical names).
3. Phase Analysis: VVP Runtime Execution

### Testcase (Verilog)
```verilog
module child;
    reg [31:0] child_reg;
    initial $display("child_reg=%0h", child_reg);
endmodule

module top;
    reg [31:0] top_reg1, top_reg2;
    child u_child();
    initial begin
        $display("top_reg1=%0h top_reg2=%0h", top_reg1, top_reg2);
    end
endmodule
```

### Affected_Files (C/C++)
[]