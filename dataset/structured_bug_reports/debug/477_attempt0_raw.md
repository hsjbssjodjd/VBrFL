### Summary
Icarus Verilog crashes during compilation when using a SystemVerilog variable part-select (with width operator) on an element of a packed array.

### Description
1. Observed Behavior: Compiling the code triggers an assertion failure: "assert: netlist.cc:2508: failed assertion packed.size() == 1", causing the compiler to abort.
2. Verilog Feature: SystemVerilog packed arrays with nested indexing and a variable part-select using the width operator ([-:]) on a slice, e.g., t[2][9 -: 8].
3. Phase Analysis: The failure occurs during Elaboration/Netlist generation (RTL Optimization), as indicated by the assertion in netlist.cc.

### Testcase (Verilog)
```verilog
module top;
    wire [3:0][9:0] t;
    wire [7:0] y;
    assign t = 40'h0;
    assign y = t[2][9 -: 8];
endmodule
```

### Affected_Files (C/C++)
["netlist.cc"]