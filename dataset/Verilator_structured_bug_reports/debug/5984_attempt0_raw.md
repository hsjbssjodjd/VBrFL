### Summary
Enabling --trace-fst causes an internal compiler error when assigning to a multi-dimensional array element using a shifted index (e.g., idx+SHIFT) and referencing that bit in an edge-sensitive event.

### Description
1. Observed Behavior: Verilator aborts with an internal error “Inconsistent assignment” at V3FuncOpt.cpp:228 only when the --trace-fst option is used; without --trace-fst the design compiles and runs fine.
2. Verilog Feature: Multi-dimensional arrays with a packed dimension that starts at a nonzero index (e.g., [M+SHIFT-1:SHIFT]), assignment to an element using an index expression with a constant offset (dim+SHIFT), and use of that bit in an edge-sensitive event control (negedge). The code uses generate-for loops and always_ff, but the key trigger is the shifted index selection and subsequent usage under tracing.
3. Phase Analysis: RTL Optimization (triggered during or after trace/FST instrumentation), as indicated by the error originating from V3FuncOpt.cpp.

### Testcase (Verilog)
```verilog
module top;
    localparam int DIM1 = 4;
    localparam int DIM2 = 8;
    localparam int SHIFT = 2;

    logic [DIM1-1:0][DIM2-1:0] in;
    logic [DIM1-1:0][DIM2+SHIFT-1:SHIFT] internal;

    generate
        for (genvar i = 0; i < DIM1; i++) begin
            for (genvar j = 0; j < DIM2; j++) begin
                assign internal[i][j+SHIFT] = in[i][j];
                always_ff @(negedge internal[i][j+SHIFT]) begin
                    $display("%0b", internal[i][j+SHIFT]);
                end
            end
        end
    endgenerate
endmodule
```

### Affected_Files (C/C++)
["V3FuncOpt.cpp"]