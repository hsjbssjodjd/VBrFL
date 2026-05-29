### Summary
Under certain optimization flags, Verilator produces incorrect simulation results where a pipeline of always_ff registers yields 1 instead of the expected 0.

### Description
- Observed Behavior: The design’s output should eventually be 0 because one always_ff block assigns '0 to a register (sig_b) and another always_ff block propagates that value through sig_c to sig_e. However, with specific optimization-related flags enabled (e.g., -fno-subst and -fno-subst-const), the runtime result is 1 instead of 0. The issue is highly unstable; minor edits or ignoring an unrelated input change can make the bug disappear.
- Verilog Feature: SystemVerilog always_ff with nonblocking assignments, literal '0 assignment to a register, and a multi-stage pipeline of registers.
- Phase Analysis: RTL Optimization. The problem correlates with optimization/substitution passes affecting value propagation and scheduling, not with parsing or elaboration, and there is no crash—only incorrect simulated values.

### Testcase (Verilog)
```verilog
module top;
    logic clk = 0;
    logic in = 0;
    logic sig_b, sig_c, sig_e;
    logic out;

    always #5 clk = ~clk;

    // Small always_ff: force sig_b to zero each cycle
    always_ff @(posedge clk) begin
        sig_b <= '0;
    end

    // Bigger always_ff: propagate through a pipeline (should remain zero)
    // The condition uses 'in' but does not change semantics.
    always_ff @(posedge clk) begin
        if (in) begin
            sig_c <= sig_b;
        end else begin
            sig_c <= sig_b;
        end
        sig_e <= sig_c;
    end

    assign out = sig_e;

    initial begin
        repeat (2) @(posedge clk);
        in <= 1'b1;  // input change that should not influence output value
        @(posedge clk);
        in <= 1'b0;
        repeat (3) @(posedge clk);
        $display("out=%0d", out);  // Expected: 0; Observed (bug): 1 under certain flags
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]