### Summary
Building Verilator with GCC 14 fails due to a C++20 constructor template-id warning being treated as an error.

### Description
- Observed Behavior: GCC 14 emits “template-id not allowed for constructor in C++20” when a macro expands to a constructor declaration using a templated class name (e.g., ActionCbVal<int>(CbType cb)) in V3OptionParser.cpp. With --enable-ccwarn, this warning becomes an error, blocking the build on Fedora 40/Rawhide.
- Verilog Feature: Not applicable; this is a host C++ build issue unrelated to Verilog constructs.
- Phase Analysis: Parsing (the failure occurs during the tool’s C++ compilation, in the option parser component, preventing any Verilog processing phases from running).

### Testcase (Verilog)
```verilog
module top;
endmodule
```

### Affected_Files (C/C++)
["src/V3OptionParser.cpp"]