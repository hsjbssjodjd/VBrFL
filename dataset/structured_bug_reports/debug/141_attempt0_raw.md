### Summary
Using the $display system task during simulation causes an abort (SIGABRT) when a VPI/PLI module is driving signals via vpi_put_value.

### Description
1. Observed Behavior: The simulator aborts with SIGABRT and an assertion failure inside vpi_put_value when $display is invoked during simulation while a VPI/PLI library is active and driving signals. The backtrace shows an assertion in vpi_priv.cc:1062, triggered via vcdr_pli.c, vpi_callback.cc, and the event scheduler.
2. Verilog Feature: The $display system task.
3. Phase Analysis: VVP Runtime Execution.

### Testcase (Verilog)
```verilog
module tb;
    initial begin
        #1 $display("hello");
    end
endmodule
```

### Affected_Files (C/C++)
["vpi_priv.cc", "vcdr_pli.c", "vpi_callback.cc", "schedule.cc", "main.cc"]