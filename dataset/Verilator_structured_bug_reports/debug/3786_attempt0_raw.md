### Summary
Verilator crashes with an internal error in V3Const when linting a reduction XOR over a concatenation of parameterized wide vectors defined using the exponent operator, triggered at larger widths (N=7).

### Description
- Observed Behavior: Running verilator with --lint-only on a module that computes a reduction XOR over the concatenation of two inputs causes an internal error: "%Error: Internal Error: ../V3Const.cpp:135: Bad word index into wide". The issue appears when the parameter N=7 (inputs are 128-bit; concatenation is 256-bit), while N=6 (inputs 64-bit; concatenation 128-bit) succeeds.
- Verilog Feature: SystemVerilog parameterized widths using the exponent operator (`**`) in ranges, concatenation (`{a,b}`), and reduction XOR (`^`).
- Phase Analysis: Elaboration (constant folding/width evaluation during compile-time linting).

### Testcase (Verilog)
```verilog
module sample #(parameter N = 7) (
    input  [2**N-1:0] a,
    input  [2**N-1:0] b,
    output            c
);
    assign c = ^{a, b};
endmodule
```

### Affected_Files (C/C++)
["V3Const.cpp"]