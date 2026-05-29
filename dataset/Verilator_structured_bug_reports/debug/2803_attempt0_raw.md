### Summary
Variable-indexed part-select assignment that extends beyond a signal’s width is not truncated, causing the out-of-range bits to be stored and later reappear after shifts, leading to incorrect simulation results.

### Description
1. Observed Behavior:
   - Assigning to an indexed part-select (+:) where the selected range extends past the declared width of a vector incorrectly preserves the full RHS value instead of discarding out-of-range bits.
   - The stored value appears larger than the signal’s declared width (e.g., a 2-bit vector showing value 4).
   - Subsequent right-shift operations (>>) can move those erroneously preserved out-of-range bits into the visible range, further corrupting results.

2. Verilog Feature:
   - Indexed part-select with variable base: foo[offset +: width], specifically when the selected slice extends beyond the vector bounds.
   - Interaction with arithmetic shift/right-shift (>>).

3. Phase Analysis:
   - RTL Optimization: The issue likely stems from code generation/width inference for variable indexed part-select assignments not masking the RHS to the in-range portion of the LHS, unlike the constant-offset case where Verilator applies bounds checks and truncation. This indicates a lowering/optimization bug rather than parsing or elaboration.

### Testcase (Verilog)
```verilog
module top;
    logic [1:0] foo;
    logic       offset;

    initial begin
        foo = 2'b00;
        offset = 1'b1;              // Selects bits [2:1] of foo; bit 2 is out-of-range
        foo[offset +: 2] = 2'b10;   // Expected: discard out-of-range bit -> foo remains 0
        $display("foo = %0d, downshifted = %0d", foo, (foo >> 1));
    end
endmodule
```

### Affected_Files (C/C++)
[]