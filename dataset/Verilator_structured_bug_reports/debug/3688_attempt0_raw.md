### Summary
Building Verilator’s SystemC examples with C++17 causes generated C++ to fail to compile due to type mismatches on wide vector ports.

### Description
1. Observed Behavior: When compiling the generated C++ for a SystemC example under C++17, the build fails with errors such as “cannot convert sc_core::sc_in<sc_dt::sc_bv<70>> to WDataInP” in calls to VL_ADD_W, and invalid operators (e.g., XOR, AND) applied between SystemC signal types and unsigned integers. These errors disappear when using C++14.
2. Verilog Feature: Wide vector arithmetic on top-level ports (e.g., 70-bit sc_bv signals) leading to generated wide operations (VL_ADD_W) and coverage/toggle logic on wide outputs.
3. Phase Analysis: Elaboration (code generation). The issue manifests during C++ compilation of the generated model, indicating incorrect C++ emission for SystemC wide ports rather than a runtime or parsing failure.

### Testcase (Verilog)
```verilog
module top(
    input  [69:0] in_wide,
    output [69:0] out_wide
);
    assign out_wide = in_wide + 70'h1;
endmodule
```

### Affected_Files (C/C++)
["/home/test/verilator/examples/cmake_tracing_sc/build/CMakeFiles/example.dir/Vtop.dir/Vtop___024root__DepSet_h84412442__0.cpp", "/home/test/verilator/include/verilated_funcs.h", "/home/test/verilator/include/verilated.h"]