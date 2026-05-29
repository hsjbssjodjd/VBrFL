### Summary
Parallel Verilator build with split generated C++ files fails when compiling a SystemVerilog extended class due to a missing generated header.

### Description
1. Observed Behavior: During the C++ compilation stage of the Verilator build, compilation fails with a fatal error indicating a missing header file: “Vtop___024unit__03a__03aCls2.h” when compiling “Vtop___024unit__03a__03aCls2__1.cpp”. This occurs when Verilator splits the generated C++ output across multiple files and builds in parallel.
2. Verilog Feature: SystemVerilog class inheritance (a class extending another class) with a task in the derived class repeatedly calling a base class task.
3. Phase Analysis: Elaboration (code generation) leading to C++ compilation; the failure manifests during the generated C++ compilation step due to incorrect/missing header generation or include dependency handling.

### Testcase (Verilog)
```verilog
class Cls1;
  int ctr;
  task run();
    $display("%0d", ctr);
    ctr = ctr +