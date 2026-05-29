### Summary
Verilator incorrectly rejects using interface member dotted references inside a localparam constant expression (e.g., $bits of concatenated interface signals), reporting an error about parameter-resolved constants.

### Description
- Observed Behavior: Compilation fails with the error: "Parameter-resolved constants must not use dotted references" when a localparam uses $bits on a concatenation of interface signals accessed via dotted references (e.g., my_intf.signal1).
- Verilog Feature: SystemVerilog interfaces with member access (dotted references) used within a constant expression for a localparam, involving the $bits system function and concatenation.
- Phase Analysis: Elaboration (parameter resolution/constant evaluation) phase is where the restriction is enforced and the error is emitted.

### Testcase (Verilog)
```verilog
interface intf;
    logic [3:0] a;
    logic [7:0] b;
endinterface

module m (intf my_intf);
    localparam int MY_WIDTH = $bits({my_intf.a, my_intf.b});
endmodule

module top;
    intf i();
    m u(i);
endmodule
```

### Affected_Files (C/C++)
[]