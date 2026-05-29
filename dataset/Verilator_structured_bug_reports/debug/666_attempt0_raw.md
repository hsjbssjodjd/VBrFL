### Summary
Verilator crashes when compiling a structural Verilog top module that instantiates submodules, unless the --debug flag is enabled.

### Description
1. Observed Behavior: Verilator crashes during compilation of a top module (dut.v) that instantiates submodules (counter.v and limit.v). Running with --lint-only on the top module also crashes, while compiling the submodules individually succeeds. Enabling the --debug option prevents the crash and allows completion. The issue is observed in versions 3_848 and 3_850 (works in 3_847) on Ubuntu 12.04 i686.
2. Verilog Feature: Structural Verilog with module instantiation and port connections between a top module and submodules.
3. Phase Analysis: Elaboration. The crash occurs when analyzing the top-level module’s instantiations and interconnections (hierarchical elaboration), since parsing succeeds for individual submodules and lint-only of the top still crashes, and no runtime/simulation is involved.

### Testcase (Verilog)
```verilog
module limit #(parameter WIDTH = 8) (
    input  wire [WIDTH-1:0] in,
    input  wire [WIDTH-1:0] max,
    output wire             hit
);
    assign hit = (in == max);
endmodule

module counter #(parameter WIDTH = 8) (
    input  wire             clk,
    input  wire             rst_n,
    output reg  [WIDTH-1:0] out
);
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) out <= {WIDTH{1'b0}};
        else        out <= out + 1'b1;
    end
endmodule

module dut (
    input  wire        clk,
    input  wire        rst_n,
    input  wire [7:0]  max,
    output wire        limit_hit
);
    wire [7:0] count;

    counter #(.WIDTH(8)) u_counter (
        .clk  (clk),
        .rst_n(rst_n),
        .out  (count)
    );

    limit #(.WIDTH(8)) u_limit (
        .in (count),
        .max(max),
        .hit(limit_hit)
    );
endmodule
```

### Affected_Files (C/C++)
[]