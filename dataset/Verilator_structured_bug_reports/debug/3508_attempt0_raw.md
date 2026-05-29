### Summary
In Verilator 5 (develop-v5), the DPI export trigger never fires in the NBA region due to using the active-region trigger vector instead of the NBA trigger vector in generated scheduling code, causing incorrect simulation ordering.

### Description
1. Observed Behavior: The generated eval_nba code guards an ico/combinational sequence with __VactTriggered instead of __VnbaTriggered. Since __VactTriggered is zero during the NBA phase, the condition is never true, so combinational/sequent work that should be triggered by a DPI export in the NBA region does not run. This results in missed updates and incorrect scheduling/ordering when DPI-exported tasks/functions perform NBA updates.
2. Verilog Feature: SystemVerilog DPI export (export "DPI-C") combined with non-blocking assignments (<=) and event-region scheduling (active vs NBA).
3. Phase Analysis: VVP Runtime Execution. The issue manifests at simulation runtime due to incorrect trigger vector checks in the generated code (originating from scheduling code generation).

### Testcase (Verilog)
```verilog
module top;
    logic a;
    logic y;

    export "DPI-C" task set_a;
    task set_a(input bit v);
        a <= v; // NBA update via DPI-exported task
    endtask

    // Combinational logic that should re-evaluate when 'a' changes due to NBA
    always_comb y = a;
endmodule
```

### Affected_Files (C/C++)
["src/V3Sched.cpp"]