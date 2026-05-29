### Summary
The --lint-only mode runs optimization passes, causing excessive memory usage during compilation instead of limiting work to lint checks.

### Description
1. Observed Behavior: Compiling a large design with --lint-only consumes approximately 150GB of RAM; adding -O0 reduces memory usage to around 5GB, indicating that optimization is being performed during linting.
2. Verilog Feature: General large design compilation with standard modules and combinational logic; no specific Verilog construct is implicated.
3. Phase Analysis: RTL Optimization

### Testcase (Verilog)
```verilog
module top;
    localparam N = 32;
    wire [N-1:0] y;
    genvar i;
    generate
        for (i = 0; i < N; i = i + 1) begin : g
            assign y[i] = 1'b1 & ~1'b0;
        end
    endgenerate
endmodule
```

### Affected_Files (C/C++)
[]