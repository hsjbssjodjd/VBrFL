### Summary
Running Verilator 5.036 on FreeBSD fails during C++ support library compilation due to missing pthread_np.h, leading to undefined pthread_*affinity_np symbols.

### Description
1. Observed Behavior: When invoking Verilator, compilation of the support file verilated_threads.cpp fails with errors indicating undeclared identifiers for pthread_getaffinity_np and pthread_setaffinity_np on FreeBSD. This results in a build failure (verilated_threads.o does not compile).
2. Verilog Feature: None; the issue is in Verilator’s C++ threading support library and is unrelated to specific Verilog constructs.
3. Phase Analysis: Elaboration (C++ compilation of generated model and support library).

### Testcase (Verilog)
```verilog
module top;
    initial $finish;
endmodule
```

### Affected_Files (C/C++)
["include/verilated_threads.cpp"]