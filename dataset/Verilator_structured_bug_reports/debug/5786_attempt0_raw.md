### Summary
Overriding a realtime parameter with a time literal that includes units (e.g., 1ns) causes Verilator to crash with an internal assertion in V3Width.

### Description
1. Observed Behavior: Compilation aborts with an internal assertion at src/V3Width.cpp:1519 when a module parameter of type realtime is overridden using a time literal with units (e.g., 1ns). The issue is reported as an assertion failure; the title also references a “$time import no units” error.
2. Verilog Feature: SystemVerilog realtime-typed parameter initialized and overridden with time literals that include units (e.g., 10ns, 1ns), relying on timeunit/timeprecision.
3. Phase Analysis: RTL Optimization (width analysis pass). The failure occurs in Verilator’s V3Width pass, indicating it’s after parsing and elaboration, during width computation/optimization.
4. 

### Testcase (Verilog)
```verilog
module vip_snitch_cluster #(
    parameter realtime ClkPeriod = 10ns
);
    timeunit 1ns/1ps;
endmodule

module top;
    timeunit 1ns/1ps;
    vip_snitch_cluster #(
        .ClkPeriod(1ns)
    ) vip();
endmodule
```

### Affected_Files (C/C++)
["src/V3Width.cpp"]