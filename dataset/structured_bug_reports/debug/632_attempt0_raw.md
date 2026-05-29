### Summary
Running vvp on an iverilog-compiled design that uses a SystemVerilog packed+unpacked (2D) array port causes a runtime syntax error.

### Description
1. Observed Behavior: After successful compilation with iverilog (-g2012), executing the generated a.out with vvp reports a "syntax error" at runtime.
2. Verilog Feature: SystemVerilog packed+unpacked arrays (a packed vector with an unpacked dimension) passed through module ports (e.g., output logic [15:0] arr[0:5]).
3. Phase Analysis: The issue occurs during VVP Runtime Execution, indicating that iverilog emits invalid vvp IR for this construct, which vvp then fails to parse.

### Testcase (Verilog)
```verilog
module tb;
    logic clk = 0;
    logic rstb = 0;
    logic [15:0] errorSumsFull[0:5];

    sub u_sub(clk, rstb, errorSumsFull);

    always #5 clk = ~clk;

    initial begin
        #10 rstb = 1;
        #20 $finish;
    end
endmodule

module sub(
    input  logic clk,
    input  logic rstb,
    output logic [15:0] sums[0:5]
);
    always @(negedge clk or negedge rstb) begin
        if (!rstb) begin
            sums[0] <= 0;
            sums[1] <= 0;
            sums[2] <= 0;
            sums[3] <= 0;
            sums[4] <= 0;
            sums[5] <= 0;
        end else begin
            sums[0] <= 1;
            sums[1] <= 2;
            sums[2] <= 3;
            sums[3] <= 4;
            sums[4] <= 5;
            sums[5] <= 6;
        end
    end
endmodule
```

### Affected_Files (C/C++)
[]