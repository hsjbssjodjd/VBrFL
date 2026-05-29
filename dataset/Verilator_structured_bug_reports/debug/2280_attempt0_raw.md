### Summary
Verilator’s --build option conflicts with the intended CMake integration, causing recursive invocations and flaky builds when run in directories with a CMakeLists.txt.

### Description
1. Observed Behavior: When Verilator is run with --make cmake --build from a directory containing a CMakeLists.txt, it attempts to use that CMake project directly. This triggers CMake to invoke Verilator again (via the provided CMake “verilate” function), leading to recursive re-invocation with different options and CMake building the wrong output. The test t_flag_build_cmake passes on a clean checkout and first rerun, but fails on a second rerun, indicating nondeterministic/flaky behavior.
2. Verilog Feature: N/A (issue is with build system/driver option handling rather than a Verilog construct).
3. Phase Analysis: Parsing (the issue occurs in the pre-parsing command-line/build integration stage prior to any Verilog compilation).

### Testcase (Verilog)
```verilog
module top;
endmodule
```

### Affected_Files (C/C++)
["src/Verilator.cpp"]