### Summary
Generated C++ from Verilator fails to compile with an undeclared __Vdeeptemp temporary when using multi-threaded compilation with clang, triggered by multiple always_ff blocks with async resets.

### Description
1. Observed Behavior: Verilator generates a C++ file that fails to compile with clang, reporting an undeclared variable error for a temporary named __Vdeeptemp_* in the generated file (e.g., Vt_depth_flop___024root__DepSet_h66e87802__0.cpp:183:5: error: '__Vdeeptemp_h55f4913b__2' was not declared in this scope). This occurs only when using --threads and --compiler clang.
2. Verilog Feature: SystemVerilog always_ff procedural blocks with asynchronous resets, driving individual bits of a vector.
3. Phase Analysis: RTL Optimization / Code Generation phase (the bug manifests as incorrect C++ emission, leading to a compile-time error in the generated code, prior to any simulation).

### Testcase (Verilog)
```verilog
module top;
    logic clk_1, clk_2, clk_3, clk_4, clk_5, clk_6, clk_7, clk_8, clk_9;
    logic clk_10, clk_11, clk_12, clk_13, clk_14, clk_15, clk_16, clk_17, clk_18, clk_19;
    logic rstn_1, rstn_2, rstn_3, rstn_4, rstn_5, rstn_6, rstn_7, rstn_8, rstn_9;
    logic rstn_10, rstn_11, rstn_12, rstn_13, rstn_14, rstn_15, rstn_16, rstn_17, rstn_18, rstn_19;
    logic [19:0] out;

    always_ff @(posedge clk_1 or negedge rstn_1)  if (rstn_1  == 0) out[1]  <= 1'b0;
    always_ff @(posedge clk_2 or negedge rstn_2)  if (rstn_2  == 0) out[2]  <= 1'b0;
    always_ff @(posedge clk_3 or negedge rstn_3)  if (rstn_3  == 0) out[3]  <= 1'b0;
    always_ff @(posedge clk_4 or negedge rstn_4)  if (rstn_4  == 0) out[4]  <= 1'b0;
    always_ff @(posedge clk_5 or negedge rstn_5)  if (rstn_5  == 0) out[5]  <= 1'b0;
    always_ff @(posedge clk_6 or negedge rstn_6)  if (rstn_6  == 0) out[6]  <= 1'b0;
    always_ff @(posedge clk_7 or negedge rstn_7)  if (rstn_7  == 0) out[7]  <= 1'b0;
    always_ff @(posedge clk_8 or negedge rstn_8)  if (rstn_8  == 0) out[8]  <= 1'b0;
    always_ff @(posedge clk_9 or negedge rstn_9)  if (rstn_9  == 0) out[9]  <= 1'b0;
    always_ff @(posedge clk_10 or negedge rstn_10) if (rstn_10 == 0) out[10] <= 1'b0;
    always_ff @(posedge clk_11 or negedge rstn_11) if (rstn_11 == 0) out[11] <= 1'b0;
    always_ff @(posedge clk_12 or negedge rstn_12) if (rstn_12 == 0) out[12] <= 1'b0;
    always_ff @(posedge clk_13 or negedge rstn_13) if (rstn_13 == 0) out[13] <= 1'b0;
    always_ff @(posedge clk_14 or negedge rstn_14) if (rstn_14 == 0) out[14] <= 1'b0;
    always_ff @(posedge clk_15 or negedge rstn_15) if (rstn_15 == 0) out[15] <= 1'b0;
    always_ff @(posedge clk_16 or negedge rstn_16) if (rstn_16 == 0) out[16] <= 1'b0;
    always_ff @(posedge clk_17 or negedge rstn_17) if (rstn_17 == 0) out[17] <= 1'b0;
    always_ff @(posedge clk_18 or negedge rstn_18) if (rstn_18 == 0) out[18] <= 1'b0;
    always_ff @(posedge clk_19 or negedge rstn_19) if (rstn_19 == 0) out[19] <= 1'b0;
endmodule
```

### Affected_Files (C/C++)
["Vt_depth_flop___024root__DepSet_h66e87802__0.cpp"]