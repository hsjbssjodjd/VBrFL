### Summary
Compiling a SystemVerilog dynamic array copy using new with an initializer causes an internal assertion failure during elaboration.

### Description
- Observed Behavior: The compiler reports “internal_error: net type doesn't match context type” and aborts with an assertion failure in elab_expr.cc:3475 (ntype->type_compatible(net->net_type())) when handling a dynamic array allocation with an initializer argument.
- Verilog Feature: SystemVerilog dynamic arrays and the new[] constructor with an initializer (copying from another dynamic array).
- Phase Analysis: Elaboration.

### Testcase (Verilog)
```verilog
module top;
    reg [7:0] mema[];
    reg [7:0] memb[];

    initial begin
        mema = new[4];
        memb = new[4](mema);
    end
endmodule
```

### Affected_Files (C/C++)
["elab_expr.cc"]