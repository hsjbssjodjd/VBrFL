### Summary
Verilator incorrectly treats an explicit X constant in an if-condition as true and ignores the --x-assign option, resulting in wrong code generation.

### Description
- Observed Behavior: When compiling an always block with an if (1'bx) condition, Verilator generates C++ that always takes the true branch (assigns 1), which is opposite to the Verilog standard behavior where X/Z should be treated as false in a 2-state condition. Additionally, the --x-assign option (including --x-assign unique) has no effect on this condition.
- Verilog Feature: Conditional statement (if) with an explicit X constant (1'bx) in a synchronous always @(posedge clk) block, including 4-state to 2-state evaluation semantics.
- Phase Analysis: RTL Optimization (constant folding/simplification and X handling during code generation).

### Testcase (Verilog)
```verilog
module foo(
    input wire clk,
    output reg o
);
    always @(posedge clk) begin
        if (1'bx) begin
            o <= 1'd1;
        end else begin
            o <= 1'd0;
        end
    end
endmodule
```

### Affected_Files (C/C++)
[]