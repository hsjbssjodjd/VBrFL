### Summary
Verilator 4.224 performs an incorrect logic optimization when a concatenation ties off the MSB, causing the generated code to drop the upper bit and produce wrong comparison results (incorrect simulation behavior).

### Description
1. Observed Behavior: A condition that should be unsatisfiable due to a tied-off MSB (concatenation with a 0 in the MSB) is optimized incorrectly. The generated C++ compares only bit[2] of wire_0, ignoring the MSB tie-off, so wire_2 can be asserted even though it should always be false. Verilator 4.204 produced correct behavior.
2. Verilog Feature: Vector concatenation with a constant bit in the MSB, vector slicing, and equality/inequality comparisons on slices.
3. Phase Analysis: RTL Optimization. The bug most likely arises during constant propagation/bit-width reduction in the optimization step before code generation, not during parsing or runtime execution.

### Testcase (Verilog)
```verilog
module dut;
    logic [2:0] wire_0;
    logic [3:0] wire_1;
    logic wire_2;

    assign wire_1 = {1'h0, wire_0};
    assign wire_2 = (wire_1[3:2] == 2'h2) & (wire_1[1:0] != 2'h3);
endmodule
```

### Affected_Files (C/C++)
[]