### Summary
Verilator encounters an internal error during compilation when assigning an element of an interface array to a virtual interface.

### Description
1. Observed Behavior: Compiling SystemVerilog code that assigns an interface array element (e.g., a[0]) to a virtual interface, or passes it as a virtual interface parameter to a constructor, triggers an internal error in Verilator.
2. Verilog Feature: SystemVerilog interfaces, interface arrays, and virtual interface assignment/passing (including class constructor parameters of type virtual interface).
3. Phase Analysis: Elaboration. The syntax parses correctly, and the failure occurs during the elaboration and binding of virtual interfaces with interface array elements.

### Testcase (Verilog)
```verilog
interface A;
endinterface

module top;
  A a[2]();
  initial begin
    virtual A aa = a[0];
  end
endmodule
```

### Affected_Files (C/C++)
[]