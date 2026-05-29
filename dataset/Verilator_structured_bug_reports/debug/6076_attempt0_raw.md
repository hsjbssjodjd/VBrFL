### Summary
Verilator crashes at runtime with an FST tracing assertion when a SystemVerilog package function declares a local variable.

### Description
1. Observed Behavior: The simulation aborts with an assertion failure: “Assertion failed: (hierarchicalName.rfind(' ') != std::string::npos), function declare, file verilated_fst_c.cpp, line 197.” This occurs in Verilator 5.036 (but not older versions like 5.022), and is triggered by declaring a local variable inside a package-scoped function. The issue manifests when using VPI/Cocotb but appears to be specifically related to FST tracing, not Cocotb itself.

2. Verilog Feature: SystemVerilog package-scoped function with a local variable declaration (e.g., int b_current;), along with module import of the package via “import foo_pkg::*;”.

3. Phase Analysis: VVP Runtime Execution (simulation/tracing runtime). The code compiles and elaborates successfully, and the assertion occurs during FST trace signal/scope declaration at runtime.

### Testcase (Verilog)
```verilog
package foo_pkg;
  function int foo_func(input int b);
    // Declaring this local variable triggers the runtime assertion in FST tracing
    int b_current;
    begin
      return 0;
    end
  endfunction
endpackage

module dut
  import foo_pkg::*;
(
    input  logic i,
    output logic o
);
  assign o = i;
endmodule

module dut_tb (
    input  logic i,
    output logic o
);
  dut u_dut (.*);
endmodule
```

### Affected_Files (C/C++)
["verilated_fst_c.cpp"]