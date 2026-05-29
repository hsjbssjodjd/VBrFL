### Summary
Verilator incorrectly treats a signed wire as unsigned in $display output after constant propagation of a sign-extended expression, leading to wrong decimal printing.

### Description
1. Observed Behavior: When a signed wire in the testbench is driven by an unsigned module output that originates from a sign-extended expression, $display("%0d") prints the value as unsigned (4084) instead of the correct signed value (-12) for the bit pattern 12'b1111_1111_0100.
2. Verilog Feature: The issue involves signed types, bit-select from a signed register, unary bitwise invert (~), width expansion with sign extension, concatenation assignments, module port connection with differing signedness (unsigned in the module, signed in the testbench), and $display with the %0d format specifier.
3. Phase Analysis: RTL Optimization. The bug appears during constant folding/propagation where the sign information of an expanded signed expression is lost, causing $display to treat the propagated value as unsigned.

### Testcase (Verilog)
```verilog
module ircxoylsdv (out0);
    reg signed [27:20] reg_4;
    output wire [21:10] out0;

    initial begin
        reg_4 = 0;
    end

    wire [11:0] _055_;
    wire [11:0] _023_;
    assign _055_ = ~reg_4[20];
    assign { _023_[3], _023_[1:0] } = 3'h0;
    assign { _023_[11:4], _023_[2] } = { _055_[11:4], _055_[2] };
    assign out0 = _023_;
endmodule

module tb_dut_module;
    wire signed [21:10] out0;

    ircxoylsdv uut (
        .out0(out0)
    );

    initial begin
        #1;
        $display("out0: %0d", out0);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]