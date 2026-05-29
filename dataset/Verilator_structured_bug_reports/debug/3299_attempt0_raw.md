### Summary
Verilator triggers an internal error when overriding an unpacked integer array parameter with an assignment-pattern array literal.

### Description
1. Observed Behavior: Compiling a module that overrides an unpacked int array parameter using an assignment-pattern literal ('{1, 2}) causes an internal error: "InitArray type not assigned by AstPattern/Var visitor" at V3Width.cpp:2239.
2. Verilog Feature: SystemVerilog unpacked array parameter of type int (or int unsigned) with assignment-pattern array literal used in a parameter override.
3. Phase Analysis: RTL Optimization (width/type inference pass in V3Width after parsing and elaboration).

### Testcase (Verilog)
```verilog
module mymod
  #(parameter int unsigned VAL[2] = '{1, 2})
  ();
endmodule

module top ();
  mymod #(
    .VAL('{1, 2})
  ) myinst ();
endmodule
```

### Affected_Files (C/C++)
["V3Width.cpp"]