### Summary
Reducing the loop bound (N=16) in a testbench for conditional-merge blowup causes Verilator to emit a “Loop unrolling took too long” error during compile-time optimization.

### Description
1. Observed Behavior:
   - When the parameter N is reduced to 16 in the test t/t_merge_cond_blowup.v, Verilator fails with the error: “Loop unrolling took too long; probably this is an infinite loop, or set --unroll-count above 1000000000” at the for-loop line.
   - This is unexpected because decreasing the iteration count should not trigger unrolling failure, especially with a very high unroll limit (1e9).

2. Verilog Feature:
   - Procedural for loop with a constant bound inside a combinational block (e.g., always_comb), with conditional assignments (ternary operator or if/else) that lead to condition merging during optimization.

3. Phase Analysis:
   - RTL Optimization: The failure occurs during the static loop unrolling/conditional-expression merging phase of Verilator’s compile-time optimization, not during parsing, elaboration alone, or runtime execution.

### Testcase (Verilog)
```verilog
module top #(parameter int N = 16) (
    input  logic [N-1:0] s,
    output logic [31:0]  y
);
    always_comb begin
        y = 32'h0;
        for (int i = 0; i < N; i++) begin
            y = s[i] ? (y + i) : (y ^ i);
        end
    end
endmodule
```

### Affected_Files (C/C++)
[]