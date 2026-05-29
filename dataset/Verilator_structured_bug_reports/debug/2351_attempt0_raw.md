### Summary
Verilator 4.034 fails to build due to undeclared WIFEXITED and WEXITSTATUS macros in V3Os.cpp.

### Description
1. Observed Behavior: Building the tool stops with C++ compilation errors:
   - "use of undeclared identifier 'WIFEXITED'" at V3Os.cpp:349
   - "use of undeclared identifier 'WEXITSTATUS'" at V3Os.cpp:350
   This indicates missing declarations for process status macros (typically provided by sys/wait.h) when checking the return value of system().
2. Verilog Feature: N/A (no Verilog code or language feature involved; issue is in the C++ host OS interface).
3. Phase Analysis: Tool build (C++ compilation), outside the Verilog compilation/simulation phases (i.e., not Parsing, Elaboration, RTL Optimization, or VVP Runtime Execution).

### Testcase (Verilog)
```verilog
module top;
endmodule
```

### Affected_Files (C/C++)
["V3Os.cpp"]