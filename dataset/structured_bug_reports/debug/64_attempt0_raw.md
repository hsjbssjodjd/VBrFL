### Summary
The vvp runtime’s SIGINT handler is cleared after the first Ctrl+C, so pause/resume only works once unless the handler is reinstalled.

### Description
- Observed Behavior: Pressing Ctrl+C pauses the vvp simulation once (implicit $stop), but subsequent Ctrl+C presses do not pause again because the SIGINT handler is removed after the first signal. Reinstalling the handler inside the handler restores repeated pause/resume functionality (Ctrl+C to pause, “cont” to resume).
- Verilog Feature: Runtime control via the $stop system task (implicit $stop triggered by SIGINT) and interactive “cont” command to resume.
- Phase Analysis: VVP Runtime Execution.

### Testcase (Verilog)
```verilog
module top;
    reg clk = 0;
    always #5 clk = ~clk;
endmodule
```

### Affected_Files (C/C++)
["schedule.cc"]