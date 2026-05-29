### Summary
Indexed part-select on unpacked arrays with nonzero lower bounds computes wrong index ranges, leading to erroneous compile-time bounds errors and incorrect runtime slicing.

### Description
1. Observed Behavior:
   - When slicing an unpacked array declared with a nonzero starting index using the indexed part-select syntax (start +: width), Verilator miscomputes the selected index range.
   - Compile-time case: A slice like A[-1 +: 3] on an array declared as int A[-10:10]; incorrectly reports a bounds check using indices [-11:-9] instead of the correct [-1:1], causing a compile-time error.
   - Runtime case: A slice like A[0 +: 3] assigns elements A[-10:-8] to the destination instead of A[0:2], producing incorrect simulation results.

2. Verilog Feature:
   - SystemVerilog unpacked arrays with nonzero index ranges.
   - Indexed part-select (start +: width) used for array slicing on unpacked arrays.

3. Phase Analysis:
   - Elaboration: The incorrect index range calculation and bounds checking occur during elaboration/type-checking and lowering of indexed part-selects. The runtime misselection stems from this incorrect elaboration mapping.

4. You do not need to include reproduction steps.

### Testcase (Verilog)
```verilog
module top;
    int A[-10:10];
    int slice[3];

    initial begin
        foreach (A[i]) A[i] = i;
        // Expected to select A[0], A[1], A[2], but incorrectly selects A[-10], A[-9], A[-8]
        slice = A[0 +: 3];
        $display("%0d %0d %0d", slice[0], slice[1], slice[2]);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]