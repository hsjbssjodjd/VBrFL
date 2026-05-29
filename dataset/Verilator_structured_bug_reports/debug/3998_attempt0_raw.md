### Summary
Coverage-enabled Verilator builds fail with C++ compile errors when a SystemVerilog class is present.

### Description
1. Observed Behavior:
   - When compiling with --coverage, Verilator generates C++ that fails to compile with errors such as "use of undeclared identifier 'vlSymsp'" and "use of undeclared identifier 'name'". These occur in generated files tied to class scopes (e.g., Vdut___024unit__03a__03atransaction__Vclpkg__Slow.cpp) and within the VL_COVER_INSERT macro expansion. The same design compiles and runs fine without --coverage, or if the SystemVerilog class is removed.

2. Verilog Feature:
   - SystemVerilog class definitions (in $unit or package scope), e.g., a class "transaction" defined in a .svh and used by the testbench/module.

3. Phase Analysis:
   - Elaboration (code generation/C++ backend): The failure manifests as C++ compilation errors in the generated sources due to incorrect coverage instrumentation referencing undefined symbols (e.g., vlSymsp) in class-related translation units.

### Testcase (Verilog)
```verilog
class transaction;
    int a;
    function new(int x = 0);
        a = x;  // Any non-empty class body triggers coverage instrumentation
    endfunction
endclass

module dut;
    initial begin
        transaction t = new(1);
    end
endmodule
```

### Affected_Files (C/C++)
[
  "/opt/homebrew/Cellar/verilator/5.006/share/verilator/include/verilated_threads.cpp",
  "Vdut__ALL.cpp",
  "Vdut.cpp",
  "Vdut__Syms.h",
  "Vdut___024root.h",
  "/opt/homebrew/Cellar/verilator/5.006/share/verilator/include/verilated_timing.h",
  "Vdut___024unit__03a__03atransaction__Vclpkg__Slow.cpp",
  "/opt/homebrew/Cellar/verilator/5.006/share/verilator/include/verilated_cov.h",
  "Vdut___024unit__03a__03atransaction__Vclpkg__DepSet_hbfca68f4__0__Slow.cpp"
]