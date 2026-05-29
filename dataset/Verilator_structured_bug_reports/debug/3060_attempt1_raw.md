### Summary
Overriding an untyped Verilog parameter via the command-line (-G) leads to incorrect elaborated widths/values, causing wrong simulation results.

### Description
1. Observed Behavior: When simulating a combinational floating-point format conversion (hardfloat’s recFNToRecFN) that converts double precision to single precision, Verilator produces incorrect outputs on certain test cases (both the 33-bit output and 5-bit exception flags) while Icarus Verilog produces the expected correct results. The same testbench and inputs yield consistent mismatches in Verilator but not in Icarus.
2. Verilog Feature: Untyped parameters used to determine vector widths and internal expressions, with parameter values overridden from the command line (Verilator -G). The module relies on parameter-dependent bit slicing and bus widths.
3. Phase Analysis: Elaboration. The issue is most likely in the parameter override application during elaboration (command-line -G handling of untyped parameters), leading to incorrect resolved widths/values before simulation. This is not a parsing or runtime engine issue.

### Testcase (Verilog)
```verilog
module dut #(parameter W_IN = 64, parameter W_OUT = 33)(
    input  [W_IN-1:0] in,
    output [W_OUT-1:0] out
);
    assign out = in[W_OUT-1:0];
endmodule

module issue_3060_tb #(parameter W_IN = 64, parameter W_OUT = 33);
    wire [W_IN-1:0] in  = 64'hD93441A85897D9AA;
    wire [W_OUT-1:0] out;

    dut #(.W_IN(W_IN), .W_OUT(W_OUT)) u(.in(in), .out(out));

    initial begin
        $display("in=%h W_OUT=%0d out=%h", in, W_OUT, out);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]