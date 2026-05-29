### Summary
$urandom_range returns zero for 32-bit and larger max values, failing to generate values across the full 32-bit range during simulation.

### Description
1. Observed Behavior: When calling $urandom_range with maxval >= 2^31 (e.g., 32'hffff_ffff) and minval = 0, the function returns only zeros. For smaller max values (e.g., 32'h0fff_ffff), it produces varied, non-zero random values as expected.
2. Verilog Feature: SystemVerilog system function $urandom_range (random number generation with a specified inclusive range).
3. Phase Analysis: VVP Runtime Execution. The code compiles and runs, but the runtime behavior of $urandom_range is incorrect, likely due to signed/overflow handling in the simulator’s runtime implementation of the system function.

### Testcase (Verilog)
```verilog
module top;
  initial begin
    $display("%h", $urandom_range(32'hffff_ffff, 32'h0));
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]