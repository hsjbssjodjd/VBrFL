### Summary
Unclear naming convention for internal wires and registers in Verilator’s generated SystemC headers, making it difficult to identify and dump specific signals.

### Description
1. Observed Behavior: The user cannot reliably predict the names of internal signals (wire/reg) in the generated SystemC header files (e.g., obj_dir/Vdut_top_*root.h) for the purpose of selective VCD dumping. They observe hierarchical names are mangled with "__DOT__", but seek consistent rules, especially for constructs like generate blocks, functions, and tasks.
2. Verilog Feature: Hierarchical signal naming across module instances and generate blocks; references to functions and tasks (though they typically don’t create persistent nets).
3. Phase Analysis: Elaboration (name mangling and code generation mapping Verilog hierarchy to generated C++/SystemC identifiers).

### Testcase (Verilog)
```verilog
module dut2(input clk, input a, output reg dout);
    always @(posedge clk) dout <= a;
endmodule

module dut1(input clk, input [1:0] a, output [1:0] dout);
    wire w0;
    assign w0 = a[0];
    dut2 u2_0(.clk(clk), .a(w0), .dout(dout[0]));
    if (1) begin : g
        dut2 u2_1(.clk(clk), .a(a[1]), .dout(dout[1]));
    end
endmodule

module issue_5045_tb;
    reg clk;
    reg [1:0] a;
    wire [1:0] q;

    dut1 dut1_inst(.clk(clk), .a(a), .dout(q));

    // clock
    initial clk = 0;
    always #1 clk = ~clk;

    // stimulus and finish
    initial begin
        a = 2'b00;
        repeat (4) begin
            #1 a = a + 1;
            #2; // wait a full clock period
        end
        #1 $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]