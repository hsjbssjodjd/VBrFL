### Summary
Parallel compilation of generated C++ fails when a SystemVerilog class extends another class due to missing header dependency ordering in parallel builds.

### Description
1. Observed Behavior: When building with VM_PARALLEL_BUILDS=1, the generated C++ for a derived SystemVerilog class attempts to inherit from a base class that is only forward-declared in the derived class header. This causes C++ compile errors: “invalid use of incomplete type” and that the base type is “not a direct base,” indicating the base class definition was not visible when compiling the derived class.
2. Verilog Feature: SystemVerilog class inheritance (class extends).
3. Phase Analysis: Elaboration/code generation phase leading to C++ compilation; the issue manifests during compilation of generated C++ due to incorrect include/dependency handling, not during Parsing, RTL Optimization, or runtime execution.

### Testcase (Verilog)
```verilog
module issue_2775_tb;
  class class1;
  endclass

  class class2 extends class1;
  endclass

  class1 c1;
  class2 c2;

  int begin0, begin1, begin2, begin3;

  initial c1 = new();
  initial c2 = new();
  initial #1 $finish;
endmodule
```

### Affected_Files (C/C++)
["Vtop.cpp", "Vtop___024unit.cpp", "Vtop___024unit__03a__03aclass1__Vclpkg.cpp", "Vtop___024unit__03a__03aclass2__Vclpkg.cpp", "Vtop___024unit__03a__03aclass2__Vclpkg.h"]