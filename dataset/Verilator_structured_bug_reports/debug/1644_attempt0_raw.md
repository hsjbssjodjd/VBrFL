### Summary
Verilator versions 4.022 and 4.024 exhibit a significant performance regression compared to 4.020, likely due to changes in V3Case case-statement handling that cause excessive code generation.

### Description
1. Observed Behavior: Upgrading from Verilator 4.020 to 4.022/4.024 results in approximately 30x more C++ output bytes, 10x larger compiled object size, and a 5x increase in Verilator runtime.
2. Verilog Feature: Case statements (likely including case/casez handling).
3. Phase Analysis: RTL Optimization (code transformation of case statements, e.g., V3Case pass), leading to code bloat during compilation/code generation rather than at parse or runtime.

### Testcase (Verilog)
```verilog
module top(
    input  [3:0] sel,
    input  [31:0] a, b, c, d,
    output reg [31:0] y
);
always @* begin
    casez (sel)
        4'b1???:  y = a;
        4'b01??:  y = b;
        4'b001?:  y = c;
        4'b0001:  y = d;
        default:  y = 32'h00000000;
    endcase
end
endmodule
```

### Affected_Files (C/C++)
[]