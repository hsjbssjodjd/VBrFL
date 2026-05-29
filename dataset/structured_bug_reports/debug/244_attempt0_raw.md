### Summary
Icarus Verilog computes 2 ** in with an unsized constant as a 32-bit result instead of the 64-bit context-determined width, causing incorrect truncation in the output.

### Description
1. Observed Behavior: When evaluating a continuous assignment out = 2 ** in where out is 64 bits wide and in ranges from 0 to 63, Icarus Verilog produces correct one-hot results up to index 31, but outputs all zeros for indices 32 through 63. Replacing the unsized constant 2 with a sized constant 2'd2 yields the correct 64-bit one-hot pattern, indicating that the unsized constant is incorrectly treated as 32-bit and not zero-extended to the context width.

2. Verilog Feature: The issue involves the '**' (power) operator combined with an unsized numeric constant and context-determined expression widths in a continuous assignment. It specifically relates to the LRM rule that unsized constants in expressions wider than 32 bits must be zero-extended (for unsigned) or sign-extended (for signed).

3. Phase Analysis: Elaboration. The bug most likely occurs during width/type resolution and constant propagation in the elaboration phase, where the unsized constant is not being extended to the 64-bit context, resulting in the runtime using a 32-bit base for the power operation.

### Testcase (Verilog)
```verilog
module top;
    wire [63:0] out;
    reg  [5:0]  in;

    assign out = 2 ** in;

    initial begin
        in = 31; #1 $display("%0d: %064b", in, out);
        in = 32; #1 $display("%0d: %064b", in, out);
        in = 63; #1 $display("%0d: %064b", in, out);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]