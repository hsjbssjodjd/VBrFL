### Summary
Enabling the --sanitize (AddressSanitizer) option causes multiple tests to fail due to memory leaks and heap buffer overflows, blocking ASan in CI.

### Description
1. Observed Behavior: When running with the new --sanitize (ASan) option, numerous tests (initially 37) fail. AddressSanitizer reports primarily memory leaks and some heap buffer overflows across various test domains (DPI, VPI, and tracing).
2. Verilog Feature: The failures involve runtime features exercised by tests using VPI (callbacks, time, get, memory/module/var access), DPI imports, and waveform tracing (FST, public signals/functions, reopen/renew scenarios).
3. Phase Analysis: VVP Runtime Execution — the issues arise during simulation runtime (executing generated C++/runtime libraries), not during parsing or elaboration.

### Testcase (Verilog)
```verilog
module top;
    reg clk;
    initial begin
        $dumpfile("asan_trace.fst");
        $dumpvars(0, top);
        clk = 0;
        repeat (4) begin
            #1 clk = ~clk;
        end
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]