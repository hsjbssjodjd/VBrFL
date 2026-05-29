### Summary
Array assignment patterns fail to compile when their keys use scoped (package-qualified) names.

### Description
1. Observed Behavior: When using an array assignment pattern with keyed elements, the compiler rejects or mishandles cases where the pattern keys are scoped identifiers (e.g., package-qualified constants), causing the assignment literal to not work.
2. Verilog Feature: SystemVerilog array assignment pattern with keyed elements using scoped (package-qualified) names.
3. Phase Analysis: Parsing

### Testcase (Verilog)
```verilog
package P;
  localparam int IDX0 = 0;
  localparam int IDX1 = 1;
endpackage

module top;
  int arr[2];
  initial begin
    arr = '{P::IDX0: 5, P::IDX1: 7, default: -1};
  end
endmodule
```

### Affected_Files (C/C++)
[]