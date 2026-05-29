### Summary
Building Verilator with the VL_LEAK_CHECKS define fails due to a missing V3Global::clear method, causing a C++ compilation error.

### Description
- Observed Behavior: When compiling Verilator (version 4.040) on FreeBSD 12.2 with -DVL_LEAK_CHECKS, the build fails with a C++ error: "../Verilator.cpp:586:14: error: no member named 'clear' in 'V3Global' v3Global.clear();". This indicates the code calls a non-existent method on V3Global under leak-check configuration.
- Verilog Feature: None; the issue is independent of any Verilog constructs and arises during the compiler’s C++ build.
- Phase Analysis: Parsing. The failure occurs during the compiler’s build-time initialization prior to any Verilog design processing, effectively preventing the Parsing phase from starting.

### Testcase (Verilog)
```verilog
module top;
endmodule
```

### Affected_Files (C/C++)
["../Verilator.cpp"]