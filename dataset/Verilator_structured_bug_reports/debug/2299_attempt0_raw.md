### Summary
Indexing a concatenated vector reintroduces activity on a gated clock, causing an always @(posedge ...) to trigger despite the clock being disabled, resulting in incorrect simulation behavior.

### Description
- Observed Behavior: An always block with a posedge sensitivity to clks[0] triggers on every tick of clk even though clks[0] is derived from a gated clock that remains 0 (clk_en = 0). Waveforms show clk_gated and clks[1:0] at 0, yet the posedge event still fires.
- Verilog Feature: Vector concatenation and bit indexing used to route a clock into an event control: wire [1:0] clks = {1'b0, clk_gated}; followed by always @(posedge clks[0]). Also involves clock gating via bitwise AND.
- Phase Analysis: RTL Optimization. The issue likely arises during optimization or signal splitting for vectors, where the event control on an indexed bit of a concatenated vector is incorrectly tied to the original source clock, ignoring the constant gating. The mention of the var_split directive affecting behavior further points to an optimization/signal splitting bug rather than parsing or runtime execution.

### Testcase (Verilog)
```verilog
module t(input clk);
    reg clk_en = 1'b0;
    wire clk_gated = clk & clk_en;
    wire [1:0] clks = {1'b0, clk_gated};

    always @(posedge clks[0])
        $display("ERROR: clks[0] should not be active!");
endmodule

module top;
    reg clk = 0;
    t uut(.clk(clk));

    initial begin
        repeat (10) begin
            #5 clk = ~clk;
        end
        #10 $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]