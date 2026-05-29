### Summary
Icarus Verilog crashes with an assertion failure during elaboration when applying a reduction OR to a field of a packed union inside a packed struct.

### Description
1. Observed Behavior: Compiling the provided SystemVerilog code with iverilog -g2012 aborts with an assertion failure: "assert: elab_expr.cc:6330: failed assertion expr_type_ != IVL_VT_NO_TYPE". The crash occurs when using a reduction OR operator on a selected field (inp.u.a) within a packed union nested inside a packed struct. Workarounds like "| (inp.u.a | 0)" or using a packed union without the enclosing packed struct do not trigger the crash.
2. Verilog Feature: SystemVerilog packed struct containing a packed union, field selection, and the unary reduction OR operator applied to a packed logic vector.
3. Phase Analysis: Elaboration phase (the assertion is in elab_expr.cc, indicating an internal type resolution/elaboration issue rather than parsing or runtime execution).

### Testcase (Verilog)
```verilog
typedef struct packed {
    union packed {
        logic [2:0] a;
        logic [2:0] b;
    } u;
} s1;

module top(input s1 inp, output logic out);
    assign out = | inp.u.a;
endmodule
```

### Affected_Files (C/C++)
["elab_expr.cc"]