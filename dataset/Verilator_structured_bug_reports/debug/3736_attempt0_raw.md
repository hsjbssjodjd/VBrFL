### Summary
UNUSEDSIGNAL warnings are not emitted when Verilator is invoked with the --coverage flag, even for clearly unused registers.

### Description
- Observed Behavior: When compiling with --coverage, Verilator does not raise the %Warning-UNUSEDSIGNAL for an unused reg and proceeds normally. Without --coverage, the warning is emitted and treated as fatal, causing the build to exit. This indicates that enabling coverage instrumentation suppresses or alters unused-signal detection.
- Verilog Feature: Unused signal declaration (reg) within a module.
- Phase Analysis: RTL Optimization. The issue likely arises during the lint/usage analysis and dead code detection phase, where coverage instrumentation changes signal usage accounting and prevents the UNUSED SIGNAL warning from triggering.

### Testcase (Verilog)
```verilog
module top;
    reg unused_reg;  // Should trigger UNUSEDSIGNAL
    initial begin
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
["sim_main.cpp"]