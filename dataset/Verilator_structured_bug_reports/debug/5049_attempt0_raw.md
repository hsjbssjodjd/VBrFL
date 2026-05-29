### Summary
SystemVerilog array locator methods (e.g., min) on fixed-size unpacked arrays return an incorrect value/type at runtime instead of the required queue result.

### Description
1. Observed Behavior: When invoking x.min on a fixed-size unpacked array (int unsigned x[3] = '{0,1,2};), $display prints a large, varying integer value instead of the expected queue literal '{'h0}. The same operation works correctly when x is a queue (int unsigned x[$]). This indicates the method return is mis-typed or mis-handled for fixed-size unpacked arrays.
2. Verilog Feature: SystemVerilog array locator methods (min, max) as defined in LRM 2023 7.12.1, which should return a queue for all array types.
3. Phase Analysis: Elaboration. The issue appears to stem from incorrect type resolution/binding of the array locator method return type for fixed-size unpacked arrays (e.g., wrong $typename), leading to incorrect generated runtime behavior rather than a parsing error or runtime engine failure.

### Testcase (Verilog)
```verilog
module top;
  int unsigned x[3] = '{0, 1, 2};
  initial begin
    $display(x.min);
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]