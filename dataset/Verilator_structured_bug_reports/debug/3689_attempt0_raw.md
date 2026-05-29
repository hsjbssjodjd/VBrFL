### Summary
In Verilator 5, enabling --protect-lib causes the debug build of the generated library to leak source file names and signal/event identifiers, defeating the intended protection.

### Description
- Observed Behavior: When compiling with --protect-lib in Verilator 5, the generated C++ debug library contains cleartext strings revealing Verilog source file names, line numbers, and event/signal names (e.g., "@([event] t.ping)", "t_timing_pong.v", line numbers), which should be obscured under protection.
- Verilog Feature: Event controls (event declarations, trigger "->", and waits "@(event)"), and timed delays using "#" (e.g., #1, #2, #3) within initial blocks.
- Phase Analysis: RTL Optimization (code generation) — the leak occurs during C++ code emission and debug instrumentation, not during parsing or runtime execution.

### Testcase (Verilog)
```verilog
module t;
    event ping, pong;

    initial begin
        -> ping;
        #1 -> pong;
        #2 -> ping;
        #3 -> pong;
    end

    initial begin
        @(ping);
        @(pong);
    end
endmodule
```

### Affected_Files (C/C++)
[]