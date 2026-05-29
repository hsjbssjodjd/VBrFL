### Summary
Disabling optimizations with the -O0 flag causes incorrect simulation results in the t_math_signed3 test due to mis-evaluation of signed arithmetic.

### Description
1. Observed Behavior: When running the t_math_signed3 test with -O0, checks fail with messages like "got='h0 exp='hf" at line 44, and additional mismatches occur at lines 47, 69, and 70. This indicates wrong computed values at runtime rather than a crash.
2. Verilog Feature: Signed arithmetic and shift semantics (particularly arithmetic right shift >>> and sign extension/width truncation behavior for negative values).
3. Phase Analysis: RTL Optimization. The failure only occurs when optimizations are disabled (-O0), suggesting a bug in code generation/optimization handling of signed math rather than parsing or elaboration; it manifests as incorrect runtime values due to the optimization phase affecting expression lowering.

### Testcase (Verilog)
```verilog
module top;
  logic signed [3:0] a = -1;
  logic [3:0] y;
  initial begin
    y = a >>> 8;  // Arithmetic right shift of negative should keep all ones (4'hf)
    if (y !== 4'hf) begin
      $display("got=%h exp=%h", y, 4'hf);
      $stop;
    end
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]