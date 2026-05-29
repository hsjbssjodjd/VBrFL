### Summary
Icarus Verilog 10.1 triggers a VVP runtime internal error when evaluating an equality comparison between vectors of mismatched widths.

### Description
1. Observed Behavior: During simulation, an internal error occurs: "internal error: 10vvp_cmp_eq: recv_vec4_pv(6'b000000, 0, 6, 10) not implemented". This indicates a crash in the VVP runtime when comparing a 6-bit constant to a 10-bit vector.
2. Verilog Feature: Equality comparison (==) involving sized vector literals and a differently sized reg/wire (vector width mismatch), commonly arising from parameterized module vector sizing.
3. Phase Analysis: VVP Runtime Execution.

### Testcase (Verilog)
```verilog
module top;
    reg [9:0] a;
    initial begin
        a = 10'd0;
        if (6'b000000 == a) $display("Equal");
    end
endmodule
```

### Affected_Files (C/C++)
[]