### Summary
Verilator incorrectly inherits a packed range from a previous ANSI-style port to a subsequent port that specifies a data type without a range, causing scalar ports (e.g., clk) to become multi-bit.

### Description
1. Observed Behavior:
   - When declaring multiple input ports in an ANSI-style port list where the first has a packed range (e.g., wire [N-1:0] duty) and the next specifies only a data type without a range (e.g., wire clk), Verilator incorrectly assigns the previous range to the subsequent port. This makes clk erroneously multi-bit.
   - This leads to a WIDTH warning on instance connections (expecting multi-bit clk) and errors about posedge sensitivity on a non-single-bit signal.

2. Verilog Feature:
   - ANSI-style port list with inheritance rules for direction, port kind, and data type (IEEE 1800-2017, 23.2.2.3). Specifically, a subsequent port that provides a data type (wire) should not inherit the previous port’s packed range; it should default to a 1-bit scalar.

3. Phase Analysis:
   - Elaboration: The bug arises during port/type resolution for ANSI-style port lists, where the data type and packed range for subsequent ports are incorrectly inherited.

4. You do not need to include reproduction steps.

### Testcase (Verilog)
```verilog
module m #(parameter N = 8) (
    input
        wire [N-1:0] a,
        wire         clk
);
    always_ff @(posedge clk) ;
endmodule

module top(input wire clk);
    wire [7:0] a = 8'h00;
    m #(8) u (.clk(clk), .a(a));
endmodule
```

### Affected_Files (C/C++)
[]