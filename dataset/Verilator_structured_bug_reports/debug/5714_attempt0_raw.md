### Summary
Verilator crashes with a segmentation fault when a package-defined enum value is referenced without using the enum type, due to the V3Dead pass erroneously removing the package.

### Description
1. Observed Behavior: The compiler segfaults when compiling code that references an enum enumerator from a package if only the enumerator (not the typedef’d enum type) is used.
2. Verilog Feature: SystemVerilog packages with typedef enum and external package-scoped reference to an enumerator (pkg::ENUM_VALUE).
3. Phase Analysis: RTL Optimization — specifically the V3Dead dead-code elimination pass incorrectly removes the package, leading to a null/invalid reference and segfault during optimization.

### Testcase (Verilog)
```verilog
package pkg;
  typedef enum logic [2:0] { TWO = 2, THREE = 3 } enum_t;
endpackage

module top;
  localparam int L_TWO = pkg::TWO;
endmodule
```

### Affected_Files (C/C++)
[]