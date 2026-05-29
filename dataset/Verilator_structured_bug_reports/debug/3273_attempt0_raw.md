### Summary
Building Verilator with GCC 11 fails due to a C++ template compilation error: a comparator (TspGraphTmpl::EdgeListCmp) used in std::set is not const-invocable, triggering a static assertion in libstdc++.

### Description
1. Observed Behavior: When compiling Verilator with GCC 11, the build fails with a static assertion from libstdc++: "comparison object must be invocable as const". The error arises during std::set insertion where the comparator type TspGraphTmpl<...>::EdgeListCmp is used. GCC 11 enforces that associative container comparators be const-callable; EdgeListCmp likely lacks a const-qualified operator() or equivalent. The failure is traced through V3TSP.cpp (lines 198, 463, 671) via includes V3Error.h and V3String.h.
2. Verilog Feature: Not applicable; this is a tool build (C++) issue unrelated to any Verilog construct.
3. Phase Analysis: Build-time C++ compilation failure (before any Verilog phase; Parsing/Elaboration/RTL Optimization/VVP Runtime Execution are not reached).

### Testcase (Verilog)
```verilog
module top;
endmodule
```

### Affected_Files (C/C++)
["V3TSP.cpp", "V3Error.h", "V3String.h"]