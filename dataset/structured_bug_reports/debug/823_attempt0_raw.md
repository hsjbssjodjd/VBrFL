### Summary
Icarus Verilog crashes with an assertion when a non-existent field of a SystemVerilog packed struct is referenced, instead of reporting a user-facing error.

### Description
- Observed Behavior: Compiling the testcase with iverilog -g2012 aborts with an assertion failure: "assert: elab_net.cc:640: failed assertion member", rather than producing an error about an undefined struct member.
- Verilog Feature: SystemVerilog packed struct member access with a continuous assignment targeting a struct field.
- Phase Analysis: Elaboration phase (net elaboration). Parsing succeeds, but name resolution/elaboration of the continuous assignment to a struct member fails, triggering the assertion in elab_net.cc.

### Testcase (Verilog)
```verilog
module top;
    struct packed {
        logic a, b;
    } s;
    assign s.c = 1;
endmodule
```

### Affected_Files (C/C++)
["elab_net.cc"]