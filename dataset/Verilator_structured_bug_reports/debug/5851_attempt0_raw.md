### Summary
VPI cbAfterDelay callbacks scheduled for the same simulation time are not properly removed via vpi_remove_cb, causing a removed callback to still execute.

### Description
- Observed Behavior: When two VPI cbAfterDelay callbacks are scheduled to fire at the same simulation time, and the first callback to run calls vpi_remove_cb() to remove the second, the second callback still executes despite the removal request.
- Verilog Feature: VPI (IEEE 1800) callbacks, specifically cbAfterDelay and vpi_remove_cb, related to simulation time and delay (#) scheduling.
- Phase Analysis: VVP Runtime Execution (issue arises during simulation-time callback scheduling/dispatch, not during parsing or elaboration).

### Testcase (Verilog)
```verilog
module top;
    initial begin
        // Advance time so VPI cbAfterDelay callbacks scheduled at the same time can fire
        #1;
    end
endmodule
```

### Affected_Files (C/C++)
[]