### Summary
Verilator crashes with an internal error in V3DfgPeephole reporting “Mismatched RHS width” when compiling a SystemVerilog inside set comparison on a signed 64-bit value.

### Description
- Observed Behavior: The compiler terminates with an internal error: “Internal Error: V3DfgPeephole.cpp:843: Mismatched RHS width” when compiling an expression using the inside operator, specifically at “if (b inside {1, 2})”.
- Verilog Feature: SystemVerilog inside operator (set membership) applied to a signed 64-bit logic value with unsized integer literals in the set.
- Phase Analysis: RTL Optimization. The error originates from the DFG peephole optimization pass (V3DfgPeephole), which runs after parsing and elaboration.

### Testcase (Verilog)
```verilog
module top(
    input  logic signed [63:0] b,
    output logic               res
);
    always_comb begin
        res = '0;
        if (b inside {1, 2}) begin
            res = 1'b1;
        end
    end
endmodule
```

### Affected_Files (C/C++)
["V3DfgPeephole.cpp"]