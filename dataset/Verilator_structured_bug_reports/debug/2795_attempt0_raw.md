### Summary
Verilator incorrectly reads values from little-endian unpacked arrays and misorders elements when assigning between arrays with opposite index directions.

### Description
1. Observed Behavior: The simulation prints 3 for test[1] and 1 for test2[1], while other simulators correctly print 1 and 3. Older Verilator versions printed 1,1, which is also incorrect.
2. Verilog Feature: SystemVerilog unpacked arrays with differing index ranges ([0:4] versus [4:0]) and array-to-array assignment semantics.
3. Phase Analysis: Elaboration phase (array index order mapping during static elaboration/code generation), where the index direction and element position mapping for unpacked arrays is computed.

### Testcase (Verilog)
```verilog
module top;
   initial begin
      logic [0:4][31:0] test  = '{0, 1, 2, 3, 4};
      logic [4:0][31:0] test2 = test;
      $display(test[1]);
      $display(test2[1]);
      $finish;
   end
endmodule
```

### Affected_Files (C/C++)
[]