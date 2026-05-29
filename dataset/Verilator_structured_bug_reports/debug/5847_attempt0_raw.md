### Summary
Verilator generates incorrect C++ scheduling for nonblocking assignments, causing wrong simulated values for a register array element.

### Description
1. Observed Behavior: The simulated value of addr[0] is incorrect. With specific input sequences, the expected progression is 0x00000000 → 0x44444444 → 0x22222222, but Verilator produces 0x00000000 → 0x33333333 → 0x22222222. Inspection of generated C++ shows that assignments associated with len updates are emitted after other addr assignments, so an earlier addr assignment (0x44444444) is incorrectly overwritten by a later one (0x33333333), violating Verilog nonblocking assignment ordering semantics.
2. Verilog Feature: Nonblocking assignments (<=) within a single always @(posedge clk) block to the same array element (addr[0]) under multiple conditional branches, including nested if statements; indexed reg arrays.
3. Phase Analysis: RTL Optimization (scheduling/code generation of nonblocking assignments is reordered across variables/conditions, leading to incorrect final assignment ordering).

### Testcase (Verilog)
```verilog
module SRAMAXI4(
    input  wire clk,
    input  wire reset,
    input  wire axi__0__aw__valid,
    input  wire axi__0__w__valid,
    output wire [31:0] addr_out
);
    reg [31:0] addr [1:0];
    reg [7:0]  len  [1:0];

    assign addr_out = addr[0];

    always @(posedge clk) begin
        if (reset) begin
            addr[0] <= 32'h00000000;
            len[0]  <= 8'h00;
        end else begin
            if (axi__0__w__valid) begin
                addr[0] <= 32'h22222222;
            end
            if (axi__0__aw__valid) begin
                addr[0] <= 32'h33333333;
                len[0]  <= 8'hff;
                if (axi__0__w__valid) begin
                    addr[0] <= 32'h44444444;
                end
            end
        end
    end
endmodule
```

### Affected_Files (C/C++)
["tb.cpp"]