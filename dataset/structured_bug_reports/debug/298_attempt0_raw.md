### Summary
Icarus Verilog rejects a SystemVerilog array slice (part-select) on an unpacked array, reporting an elaboration error.

### Description
1. Observed Behavior: Compilation fails with the error "cannot perform a part select on array sreg" when attempting to assign between slices of an unpacked array. The tool reports "1 error(s) during elaboration."
2. Verilog Feature: SystemVerilog array slicing (part-select) on an unpacked array (e.g., sreg[DEPTH-1:1] <= sreg[DEPTH-2:0];), within a procedural assignment.
3. Phase Analysis: Elaboration. The error message explicitly states it occurs during elaboration, indicating the front-end rejects array slicing on an unpacked array after parsing.
4. Additional Notes: The presence of nonblocking assignment with a delay (#0.2) is incidental; the failure is specifically about array part-select on an unpacked array.

### Testcase (Verilog)
```verilog
module top;
    reg [7:0] sreg [0:3];
    initial begin
        sreg[3:1] = sreg[2:0];
    end
endmodule
```

### Affected_Files (C/C++)
[]