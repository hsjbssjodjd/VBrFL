### Summary
Verilator generates invalid C++ code (array assignment) for unpacked array port connections when using --public-flat-rw, causing a C++ compilation error.

### Description
1. Observed Behavior: Building the Verilated model fails during C++ compilation with “invalid array assignment” errors in Vtop.cpp, where generated code attempts to assign one C++ array to another directly.
2. Verilog Feature: SystemVerilog unpacked array ports and signals (e.g., logic din [0:15]) connected across module boundaries.
3. Phase Analysis: The issue occurs during Elaboration/Code Generation, resulting in invalid host C++ that fails to compile (not at Parsing, RTL Optimization, or VVP Runtime Execution).

### Testcase (Verilog)
```verilog
module arr_test;
    logic din [0:15];
    array_test array_test_inst(.din(din));
endmodule

module array_test(
    input logic din [0:15]
);
endmodule
```

### Affected_Files (C/C++)
["Vtop.cpp", "Vtop__ALLcls.cpp", "verilator.cpp"]