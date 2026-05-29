### Summary
Icarus Verilog misinterprets SystemVerilog explicit sized casting by not preserving signedness, leading to incorrect zero-extension instead of sign-extension during simulation.

### Description
1. Observed Behavior: When applying an explicit sized cast (e.g., 4'(expr)) to a signed expression, Icarus Verilog produces 0111 (zero-extended) instead of the expected 1111 (sign-extended). Both 4'($signed(a)) and 4'(a_signed) yield 0111, contrary to the SystemVerilog rule that the signedness of the cast result should match the expression inside the cast.
2. Verilog Feature: SystemVerilog explicit sized cast syntax N'(expr) and signedness propagation via $signed and signed logic types.
3. Phase Analysis: Elaboration. The issue likely arises during type/signedness determination and code generation for the cast, causing the VVP runtime to operate on values with incorrect signedness. Parsing succeeds, and the error is not due to runtime execution alone but stems from incorrect elaboration semantics.

### Testcase (Verilog)
```verilog
module top;
    logic [2:0] a = 3'b111;
    logic signed [2:0] s = 3'b111;
    logic [3:0] c0, c1;
    initial begin
        c0 = 4'($signed(a));
        c1 = 4'(s);
        $display("c0: %b", c0);
        $display("c1: %b", c1);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]