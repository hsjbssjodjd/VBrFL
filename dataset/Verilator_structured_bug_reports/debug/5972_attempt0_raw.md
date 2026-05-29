### Summary
Verilator produces incorrect simulation results with the -fno-expand option: a part-select non-blocking assignment with concatenation evaluates to 1 instead of the expected 3.

### Description
1. Observed Behavior:
   - When running with -fno-expand, the simulation reports out24 == 1 after a negedge-triggered non-blocking assignment to reg_10[14:8], whereas it should be 3. A check comparing out24 to 3 fails, indicating an incorrect evaluated value of the assignment.
   - Removing -fno-expand yields the correct behavior (out24 == 3), demonstrating the issue is tied to that flag.

2. Verilog Feature:
   - Non-blocking assignment (<=) to a part-select (reg_10[14:8]) where the RHS is a concatenation of two 1-bit expressions: {1'b1, ~((in1[28] & ~(in1[28])))}.
   - Bitwise operations and reduction on a 1-bit slice, concatenation width, and zero-extension to a wider part-select.
   - Assignment of a narrower vector (reg_10 [21:8]) to a wider wire (out24 [21:5]), relying on standard LSB alignment and zero-extension.

3. Phase Analysis:
   - Most likely RTL Optimization (front-end elaboration/width handling). The behavior changes with the -fno-expand optimization flag, suggesting incorrect width/sign/concatenation handling during expression expansion or lowering rather than parsing or runtime.

### Testcase (Verilog)
```verilog
module top;
  reg clk = 1'b1;
  reg rst = 1'b0;
  reg signed [28:28] in1 = 1'b0;
  reg signed [21:8] r;
  wire [21:5] out24 = r;

  initial r = '0;

  // On negedge clk (no reset), write 7-bit slice with 2-bit concat -> should be 3, zero-extended
  always @(negedge clk or posedge rst) begin
    if (rst) r <= '0;
    else r[14:8] <= {1'b1, ~((in1[28] & ~(in1[28])))};
  end

  initial begin
    #1 clk = 1'b0;          // trigger negedge
    #1;                     // allow NBA to settle
    if (out24 !== 3) begin
      $display("ERROR: out24=%0d expected=3", out24);
      $stop;
    end
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]