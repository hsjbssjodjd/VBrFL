### Summary
Building Verilator fails due to a missing #include <memory> causing std::unique_ptr to be undefined in V3Const.cpp.

### Description
1. Observed Behavior: When compiling the Verilator source with clang 14 on Linux, the build fails with the error "no member named 'unique_ptr' in namespace 'std'" at V3Const.cpp:303. This indicates that the C++ header <memory> was not included where std::unique_ptr is used.
2. Verilog Feature: N/A (C++ tool build issue; no Verilog construct involved).
3. Phase Analysis: N/A — failure occurs during the C++ compilation of the tool itself (pre-runtime), before any Verilog Parsing, Elaboration, RTL Optimization, or VVP Runtime Execution.

### Testcase (Verilog)
```verilog
module top;
endmodule
```

### Affected_Files (C/C++)
["V3Const.cpp", "V3Const__gen.cpp"]