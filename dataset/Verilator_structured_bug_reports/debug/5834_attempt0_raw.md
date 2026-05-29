### Summary
A use-after-free in SenExprBuilder causes intermittent segmentation faults during Verilator compilation.

### Description
1. Observed Behavior: Verilator intermittently segfaults during verilation (compilation), suspected to be due to a use-after-free in SenExprBuilder. The crash is flaky in CI and reproducible locally with --debug, and was bisected to commit 0133bc6b0975d6a6811bc11c41d9b2d826d5fe89.
2. Verilog Feature: SystemVerilog mailbox class usage; sensitivity analysis for implicit sensitivity constructs (e.g., always_comb/always @* with method calls like mailbox.num()).
3. Phase Analysis: Elaboration phase (during Verilator’s compilation/analysis when building sensitivity expressions), not runtime simulation.

### Testcase (Verilog)
```verilog
module top;
    mailbox mb;
    bit ready;

    initial begin
        mb = new;
        mb.put(1);
    end

    // Trigger sensitivity analysis over a built-in class method
    always_comb begin
        ready = (mb.num() > 0);
    end
endmodule
```

### Affected_Files (C/C++)
[]