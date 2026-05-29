### Summary
Compiler crash due to assertion failure when generating vlog95 output for a bidirectional inout bus with multiple continuous drivers.

### Description
1. Observed Behavior: Icarus Verilog aborts with an assertion failure: "ivl: logic_lpm.c:2284: emit_signal_net_const_as_ca: Assertion `0' failed" when compiling to the vlog95 target.
2. Verilog Feature: Bidirectional inout port (wire) with multiple continuous assignments, including driving a constant (1'b1) and high-impedance (1'bz).
3. Phase Analysis: RTL Optimization/Code Generation in the ivl compiler for the vlog95 backend (not during VVP runtime).

### Testcase (Verilog)
```verilog
module top;
  wire data_bus;
  module_a u_a (.data(data_bus));
  module_b u_b (.data(data_bus));
endmodule

module module_a(inout wire data);
  assign data = 1'b1;
endmodule

module module_b(inout wire data);
  assign data = 1'bz;
endmodule
```

### Affected_Files (C/C++)
["logic_lpm.c"]