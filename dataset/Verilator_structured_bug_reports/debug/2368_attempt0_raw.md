### Summary
The generated _eval function is not split according to --output-split, causing excessively large functions and slow C++ compilation on large designs.

### Description
1. Observed Behavior: For large designs with many sub-blocks, Verilator generates a single monolithic _eval function that becomes very large. This increases downstream C++ compile times and may worsen with additional features (referenced as #2367). The request is to split _eval into multiple parts controlled by --output-split, potentially chaining them via tail calls to minimize runtime impact.
2. Verilog Feature: Large hierarchical designs with many submodule instances (e.g., via generate loops) and conditional combinational logic contribute to a large _eval.
3. Phase Analysis: Elaboration (code generation leading to large C++ functions and affecting C++ compilation time).

### Testcase (Verilog)
```verilog
module sub(input a, input b, output reg y);
    always @* y = a ? b : ~b;
endmodule

module top;
    parameter N = 1024;
    wire [N-1:0] a, b;
    wire [N-1:0] y;
    genvar i;
    generate
        for (i = 0; i < N; i = i + 1) begin : g
            sub u (.a(a[i]), .b(b[i]), .y(y[i]));
        end
    endgenerate
endmodule
```

### Affected_Files (C/C++)
[]