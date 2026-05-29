### Summary
Randomization of SystemVerilog multi-range unpacked arrays fails, resulting in incorrect or non-randomized values compared to single-index unpacked arrays.

### Description
1. Observed Behavior: When invoking randomization (e.g., class randomize()) on unpacked arrays declared with multi-range indices (e.g., arr[3:1][9:3]), the array elements do not randomize properly, whereas equivalent arrays using single-size indices (e.g., arr[3][8]) randomize as expected. The incorrect behavior likely manifests as unchanged default values or improper mapping of randomized values to the intended indices.
2. Verilog Feature: SystemVerilog class-based randomization of unpacked arrays declared with non-zero-based, explicit index ranges across multiple dimensions (e.g., [3:1][9:3]).
3. Phase Analysis: VVP Runtime Execution (runtime randomization logic), not parsing or elaboration.

### Testcase (Verilog)
```verilog
module top;
  class C;
    rand int ok_arr[3][8];        // Single-index unpacked array (works)
    rand int bad_arr[3:1][9:3];   // Multi-range unpacked array (fails to randomize)
  endclass

  C c;

  initial begin
    c = new;
    if (!c.randomize()) $error("randomize() failed");
    // Display a couple of elements from both arrays
    $display("ok_arr[0][0]=%0d ok_arr[2][7]=%0d", c.ok_arr[0][0], c.ok_arr[2][7]);
    $display("bad_arr[3][9]=%0d bad_arr[1][3]=%0d", c.bad_arr[3][9], c.bad_arr[1][3]);
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]