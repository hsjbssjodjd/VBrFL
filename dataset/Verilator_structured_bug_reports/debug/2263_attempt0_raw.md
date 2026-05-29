### Summary
Verilator crashes with a segmentation fault in dearrayAll when a sliced 1D array of interface instances is connected to a submodule port.

### Description
- Observed Behavior: Verilator v4.032 segfaults during compilation; debugging indicates the fault occurs in dearrayAll when handling a line that assigns a slice of a one-dimensional array of interfaces to a submodule.
- Verilog Feature: SystemVerilog interfaces, interface arrays, and array slicing (subarray of a 1D interface array) used in a module port connection.
- Phase Analysis: Elaboration (internal array/interface lowering in dearrayAll).

### Testcase (Verilog)
```verilog
interface ifc;
    logic a;
    modport mp (input a);
endinterface

module sub (ifc.mp p[1:0]);
endmodule

module top;
    ifc arr[3:0]();
    sub u (.p(arr[2:1])); // Slice of 1D interface array passed to submodule
endmodule
```

### Affected_Files (C/C++)
[]