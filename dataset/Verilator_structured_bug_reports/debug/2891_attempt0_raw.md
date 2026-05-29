### Summary
Verilator 4.200 crashes with an internal error “Only true is set in Xor tree” during coverage-enabled compilation when optimizing a reduction XOR on a small vector extracted from a concatenation and packed array slice.

### Description
1. Observed Behavior: Compilation with --coverage fails with an internal error: “Only true is set in Xor tree,” pointing to V3Const.cpp:116, when processing a module that performs a reduction XOR (^grp) updated via a nonblocking assignment inside an always_ff block.
2. Verilog Feature: SystemVerilog reduction XOR operator applied to a 4-bit vector built from selected bits of a 33-bit input; the 33-bit input itself is constructed via concatenation of a constant bit with a slice from a 2D packed array.
3. Phase Analysis: RTL Optimization phase (bit operation tree/constant folding), triggered during coverage instrumentation and expression optimization, leads to the internal error.

### Testcase (Verilog)
```verilog
module ecc_check_pipe (
    input  logic        clk,
    input  logic        bank_rd_m3,
    input  logic [32:0] data_i,
    output logic        ecc_err_o
);
    logic [3:0] grp;
    always_comb grp = {data_i[0], data_i[2], data_i[4], data_i[7]};
    always_ff @(posedge clk) if (bank_rd_m3) ecc_err_o <= ^grp;
endmodule

module twocounter (
    input  logic               clk,
    input  logic               bank_rd_vec_m3,
    input  logic [1:0][38:0]   bank_rdata_synd_vec_m3
);
    logic bank_ecc_err_vec_m4;
    ecc_check_pipe u_bank_data_ecc_check(
        .clk       (clk),
        .bank_rd_m3(bank_rd_vec_m3),
        .data_i    ({1'b0, bank_rdata_synd_vec_m3[0][31:0]}),
        .ecc_err_o (bank_ecc_err_vec_m4)
    );
endmodule
```

### Affected_Files (C/C++)
["V3Const.cpp"]