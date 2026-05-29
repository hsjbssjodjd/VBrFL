### Summary
Using --threads with a value greater than 1 together with --hierarchical causes an order-of-magnitude slowdown in simulation runtime.

### Description
1. Observed Behavior: When running simulations compiled with --hierarchical and executed with --threads n (n > 1), overall simulation performance degrades dramatically (order-of-magnitude slower) compared to single-threaded runs. This slowdown is consistent across different CPU architectures and is not attributable to memory limits. The slowdown is not observed for designs that can be compiled without --hierarchical (flat compilation).
2. Verilog Feature: Deep module hierarchy with many module instantiations (hierarchical design structure) that necessitates hierarchical compilation.
3. Phase Analysis: The issue manifests during simulation runtime execution (generated model execution), i.e., VVP Runtime Execution.

### Testcase (Verilog)
```verilog
module leaf #(parameter ID = 0) (
    input clk,
    input [31:0] in,
    output [31:0] out
);
    reg [31:0] state;
    always @(posedge clk) begin
        state <= state + ID + in[0];
    end
    assign out = (in ^ {state[15:0], state[31:16]}) + state;
endmodule

module top;
    parameter N = 64;
    reg clk = 0;
    reg [31:0] seed = 32'h12345678;

    // Create a chain of leaf modules across hierarchy to emphasize hierarchical scheduling/partitioning
    genvar i;
    generate
        for (i = 0; i < N; i = i + 1) begin : g
            wire [31:0] w;
            if (i == 0) begin : first
                leaf #(i) u (.clk(clk), .in(seed), .out(w));
            end else begin : rest
                leaf #(i) u (.clk(clk), .in(g[i-1].w), .out(w));
            end
        end
    endgenerate

    integer cycles;
    initial begin
        for (cycles = 0; cycles < 2000; cycles = cycles + 1) begin
            #1 clk = ~clk;
        end
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]