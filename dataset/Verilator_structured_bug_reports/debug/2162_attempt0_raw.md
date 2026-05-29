### Summary
After a recent change, SystemVerilog assertion failures always terminate the simulation and cannot be disabled via runtime or build options.

### Description
1. Observed Behavior: Following commit 83a1bd0675e09c400267847fa5c9df341f360a28, any failed assert statement causes the simulation to terminate unconditionally. The previous runtime control Verilated::assertOn(false) no longer prevents termination, and the behavior appears independent of whether the build was done with --assert. The switch +verilator+error+limit+50 only delays termination by limiting error reporting, not disabling it.
2. Verilog Feature: SystemVerilog assertion statements (immediate assertions).
3. Phase Analysis: VVP Runtime Execution (simulation runtime), as the termination occurs when the assertion fires during execution, not during parsing or elaboration.

### Testcase (Verilog)
```verilog
module top;
    initial begin
        $display("starting");
        assert (1'b0);
        $display("this should not execute if assert terminates");
    end
endmodule
```

### Affected_Files (C/C++)
[]