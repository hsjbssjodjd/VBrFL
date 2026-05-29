### Summary
Icarus Verilog incorrectly resolves signedness for non-ANSI port declarations by ignoring the port’s signed attribute and using only the net/variable declaration, leading to wrong sign propagation.

### Description
- Observed Behavior: When a non-ANSI style port is declared as signed but the corresponding internal net/variable is declared unsigned (or vice versa), Icarus Verilog treats the object as unsigned if the net/variable is unsigned. This violates IEEE 1800-2017 §23.2.2.1, which requires that if either the port or the net/variable is declared signed, both must be considered signed. The result is incorrect sign extension (e.g., zero-extension instead of sign-extension) during assignments or bit-width expansions.
- Verilog Feature: Non-ANSI style module port declarations and signed attribute propagation between port and corresponding net/variable declarations in SystemVerilog/Verilog.
- Phase Analysis: Elaboration. The issue arises during semantic resolution of port/net attributes after parsing, where the signedness of the port and its corresponding net/variable should be merged per the standard.

### Testcase (Verilog)
```verilog
module top(o);
    // Non-ANSI style: signed on port, unsigned on net
    output signed o;
    wire o;

    assign o = 1'sb1;

    // If 'o' is correctly treated as signed, 'w' should be 2'b11 (sign-extended).
    wire [1:0] w = o;

    initial begin
        #1 $display("o=%b w=%b", o, w);
    end
endmodule
```

### Affected_Files (C/C++)
[]