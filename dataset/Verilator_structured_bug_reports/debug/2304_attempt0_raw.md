### Summary
Verilator incorrectly handles interface array slices using indexed part-select ([a +: b] or [a -: b]), connecting the entire interface array to a port instead of only the specified slice.

### Description
1. Observed Behavior: When connecting a slice of an interface array to a module port using an indexed part-select (e.g., [base +: width]), Verilator ignores the slice bounds and attempts to connect the entire interface array. This can result in dimension mismatches or incorrect connectivity during compilation/elaboration.
2. Verilog Feature: SystemVerilog interface arrays with unpacked array slicing via indexed part-select syntax [a +: b] or [a -: b], used in module port connections.
3. Phase Analysis: Elaboration. The issue occurs during port connection and array slice resolution after parsing (i.e., during netlist/elaboration), not at runtime.

### Testcase (Verilog)
```verilog
interface ifc;
  logic a;
endinterface

module child (ifc i[2]);
  // Use the interfaces to ensure proper elaboration
  // logic k = i[0].a ^ i[1].a;
endmodule

module top;
  ifc i[4] ();
  // Correct intent: connect a slice of 2 interfaces (i[1] and i[2])
  // Bug: Verilator may attempt to connect all 4 instead of the 2-element slice
  child u1 (i[1 +: 2]);
endmodule
```

### Affected_Files (C/C++)
[]