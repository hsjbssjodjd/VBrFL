### Summary
Icarus Verilog incorrectly sizes the SystemVerilog unsized unbased literal '1 in a port connection, treating it as 1 bit and zero-extending, instead of expanding to all ones matching the port width.

### Description
1. Observed Behavior: When connecting the literal '1 to a 4-bit input port, Icarus Verilog warns that the port expects 4 bits but got 1, pads the upper bits with zeros, and the simulation prints 0001. The expected behavior per SystemVerilog is that '1 should expand to the width of the context with all bits set to 1, yielding 1111.
2. Verilog Feature: SystemVerilog unsized unbased literal ('1) used as an actual argument in a module port connection, with context-dependent sizing.
3. Phase Analysis: Elaboration. The issue arises during port binding and constant sizing/inference when elaborating the design, not during parsing or runtime execution.

### Testcase (Verilog)
```verilog
module mod0 (input [3:0] x);
    initial begin
        $display("%b", x);
        $finish;
    end
endmodule

module top;
    mod0 m('1);
endmodule
```

### Affected_Files (C/C++)
[]