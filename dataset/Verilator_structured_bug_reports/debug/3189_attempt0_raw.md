### Summary
Verilator reports a false "Duplicate declaration" error for variables declared in separate unnamed generate-if blocks, due to identical auto-generated genblk names across multiple generate regions.

### Description
1. Observed Behavior: The compiler emits an error indicating a duplicate declaration of 't.genblk1.i', pointing to two separate locations, even though the variable is declared in different generate blocks and should not conflict.
2. Verilog Feature: Unnamed generate blocks using generate-if/else statements with local declarations (e.g., integer declarations inside each branch).
3. Phase Analysis: Elaboration phase (generate block naming and hierarchical symbol resolution), not parsing or runtime execution.
4. Additional Notes: The issue appears across versions v4.108 to v4.204 and master as of v4.215 devel, suggesting a regression in genblk naming between separate generate regions.

### Testcase (Verilog)
```verilog
module t;
    generate
        if (0) integer i; else integer i;
    endgenerate
    generate
        if (0) integer i; else integer i;
    endgenerate
endmodule
```

### Affected_Files (C/C++)
[]