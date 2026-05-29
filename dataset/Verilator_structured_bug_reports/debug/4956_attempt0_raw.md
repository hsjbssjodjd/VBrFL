### Summary
Verilator 5.023 emits an incorrect runtime warning suggesting "ulimit -c" instead of "ulimit -s" when advising how to increase the system stack size.

### Description
- Observed Behavior: When running a Verilated model on Debian 12, Verilator prints a warning: "%Warning: System has stack size 8192 kb which may be too small; suggest 'ulimit -c 234607' or larger". The suggested shell command uses the wrong option; it should recommend "ulimit -s" (stack size) rather than "ulimit -c" (core file size).
- Verilog Feature: None; this is a runtime diagnostic unrelated to any specific Verilog construct.
- Phase Analysis: VVP Runtime Execution (simulation runtime of the generated model), as the message is produced during model execution rather than during compile/elaboration.

### Testcase (Verilog)
```verilog
module top;
    initial begin
        $display("start");
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]