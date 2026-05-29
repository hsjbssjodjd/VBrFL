### Summary
Verilator v5.008 triggers an internal error “Mismatched RHS width” during optimization when compiling an expression that adds two int casts (including $countones) and compares the result before connecting to a 1-bit port.

### Description
1. Observed Behavior:
   - Compilation fails with an internal error: “Internal Error: V3DfgPeephole.cpp:1135: Mismatched RHS width” when processing a module instantiation argument.
   - The same code compiles on v4.210 but fails on v5.008. It also works if the callee port is changed to int or if the “> 2” comparison is removed.

2. Verilog Feature:
   - SystemVerilog type cast to int (int'(...)).
   - System function $countones().
   - Arithmetic addition and relational comparison (>).
   - Passing the boolean comparison result into a 1-bit logic input port.

3. Phase Analysis:
   - The failure occurs during RTL Optimization (dataflow graph peephole optimization), not parsing/elaboration/runtime, as indicated by the file V3DfgPeephole.cpp in the error.

### Testcase (Verilog)
```verilog
module v(input logic t);
endmodule

module top(input logic [2:0] c);
  v v1((int'(c) + int'($countones(c))) > 2);
endmodule
```

### Affected_Files (C/C++)
["V3DfgPeephole.cpp"]