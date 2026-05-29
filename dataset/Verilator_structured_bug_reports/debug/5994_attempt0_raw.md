### Summary
Arithmetic right-shift of a small signed value by a constant larger than 32 bits produces an incorrect all-ones result instead of zero.

### Description
1. Observed Behavior: When performing an arithmetic right-shift on a 3-bit signed value 3'b011 by a large constant (36'hffff_ffff_f), Verilator returns 3'b111 (7) instead of the expected 3'b000 (0). The incorrect behavior only manifests when the shift amount exceeds 32 bits.
2. Verilog Feature: Arithmetic right-shift operator (>>>), applied to a signed vector with a large constant shift amount specified by a wide integer literal (e.g., 36'hffff_ffff_f).
3. Phase Analysis: RTL Optimization. The bug likely arises during compile-time expression handling or code generation for shift operations, particularly in handling large constant shift counts (possible 32-bit truncation/overflow or sign/width mishandling), rather than during parsing or elaboration.

### Testcase (Verilog)
```verilog
module top;
    wire signed [2:0] a = 3'b011;
    wire [2:0] y = a >>> 36'hffff_ffff_f;
    initial begin
        if (y !== 3'b000) $display("FAIL: got=%0d exp=0", y);
    end
endmodule
```

### Affected_Files (C/C++)
[]