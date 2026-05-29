### Summary
Verilator crashes with an internal error when encountering a $display format specifier %t in a module that lacks time units (timescale/timeunit/timeprecision).

### Description
- Observed Behavior: During linting with Verilator v4.200, the tool emits an internal error: "display %t has no time units," referencing V3Width.cpp:3864. This indicates a compiler crash rather than a user-facing diagnostic when formatting time with %t.
- Verilog Feature: The $display/%t time formatting specifier, which depends on the module’s time unit/timeprecision (e.g., `timescale` or `timeunit/timeprecision`).
- Phase Analysis: RTL Optimization (width/time-related analysis in the V3Width pass during static compilation).

### Testcase (Verilog)
```verilog
module top;
    initial begin
        $display("%t", $time);
    end
endmodule
```

### Affected_Files (C/C++)
["V3Width.cpp"]