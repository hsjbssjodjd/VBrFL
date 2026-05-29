### Summary
Icarus Verilog crashes with an assertion failure when compiling a wait() condition that uses a SystemVerilog queue’s size() method.

### Description
1. Observed Behavior: The compiler terminates with an assertion failure: "ivl: t-dll-proc.cc:923: virtual bool dll_target::proc_wait(const NetEvWait*): Assertion `nex' failed."
2. Verilog Feature: SystemVerilog queues (e.g., int q[$]) and the size() method used inside a wait() condition.
3. Phase Analysis: Elaboration (code generation in the iverilog compiler), not VVP runtime, as indicated by the "ivl:" prefix and the crash within t-dll-proc.cc during proc_wait handling.

### Testcase (Verilog)
```verilog
module top;
    int q[$];
    initial begin
        q.push_back(1);
        wait (q.size() > 0);
    end
endmodule
```

### Affected_Files (C/C++)
["t-dll-proc.cc"]