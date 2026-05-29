### Summary
Using a SystemVerilog unpacked array as an output port results in unknown (x) values during simulation instead of the expected driven values.

### Description
1. Observed Behavior: When a module exposes an unpacked array as an output port and assigns its elements from internal logic, the connected signals at the testbench level remain 'xxxx' during simulation. Expected values (e.g., an incrementing counter and offsets) are not observed.
2. Verilog Feature: SystemVerilog unpacked array ports (an array of vectors), specifically an output port declared as: output logic [15:0] out_data [0:3].
3. Phase Analysis: Elaboration. Parsing succeeds and the design simulates, but the values seen at the top do not reflect the internal drivers. This suggests a port binding/connection issue for unpacked array ports during elaboration (e.g., failure to properly connect each unpacked element across the module boundary), leaving the top-level array elements undriven and thus 'x'.

### Testcase (Verilog)
```verilog
module top;
    logic clk = 0;
    logic rst = 1;
    logic [15:0] out_data [0:3];

    test dut (
        .out_data(out_data),
        .clk(clk),
        .rst(rst)
    );

    always #5 clk = ~clk;

    initial begin
        #12 rst = 0;
        repeat (4) begin
            @(posedge clk);
            $display("%h %h %h %h", out_data[0], out_data[1], out_data[2], out_data[3]);
        end
        $finish;
    end
endmodule

module test (
    output logic [15:0] out_data [0:3],
    input  logic clk,
    input  logic rst
);
    logic [15:0] cnt;

    assign out_data[0] = cnt;
    assign out_data[1] = cnt + 16'd1;
    assign out_data[2] = cnt + 16'd2;
    assign out_data[3] = cnt + 16'd3;

    always @(posedge clk) begin
        if (rst) cnt <= 16'd0;
        else     cnt <= cnt + 16'd1;
    end
endmodule
```

### Affected_Files (C/C++)
[]