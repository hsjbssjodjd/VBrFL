### Summary
Verilator crashes with an internal error during optimization, reporting "Invalid zero extend" when indexing a packed 2D array with 1-bit indices derived from a function returning '0.

### Description
1. Observed Behavior: The compiler aborts with an internal error: "../V3DfgPeephole.cpp:558: Invalid zero extend" pointing at the expression array[a][a] in the source, rather than producing output or diagnostics about user code.
2. Verilog Feature: SystemVerilog features involved include:
   - A function returning logic that assigns the unsized literal '0.
   - A two-dimensional packed array declaration (logic [0:0][1:0]).
   - Double indexing into a packed array with 1-bit indices.
3. Phase Analysis: RTL Optimization phase (specifically the DFG peephole optimization pass, V3DfgPeephole), after parsing and elaboration.

### Testcase (Verilog)
```verilog
module top;
  function automatic logic foo (logic bar);
    foo = '0;
  endfunction

  logic a, res;
  logic [0:0][1:0] array;

  assign a = foo(1'b0);
  assign res = array[a][a];
endmodule
```

### Affected_Files (C/C++)
["V3DfgPeephole.cpp"]