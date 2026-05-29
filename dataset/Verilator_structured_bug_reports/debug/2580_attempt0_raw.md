### Summary
C++ compilation of the Verilator-generated harness fails on macOS due to a missing Verilated::flushCall() method in the Verilator runtime API.

### Description
1. Observed Behavior: When building the Verilator-generated simulation with clang++ on macOS, compilation fails with the error: “no member named 'flushCall' in 'Verilated'” at a call site in SoC-harness.cpp. The failure is caused by the removal of Verilated::flushCall() from the Verilator headers, while the harness code still calls it.
2. Verilog Feature: N/A (issue is due to a C++ API mismatch in the Verilator runtime, not a specific Verilog construct).
3. Phase Analysis: Elaboration (generated C++ harness compilation stage).

### Testcase (Verilog)
```verilog
module top;
    initial begin
        $display("Hello");
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
["SoC-harness.cpp", "VSoC__ALL.cpp", "VSoC.h", "include/verilated.h"]