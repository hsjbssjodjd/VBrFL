### Summary
Icarus Verilog fails to report an error for illegal nested generate loops that reuse the same genvar name.

### Description
- Observed Behavior: The compiler accepts and elaborates code with nested loop generate constructs that reuse the same genvar identifier, without emitting the required error, even though this is illegal due to name shadowing by the implicit localparam inside the generate block.
- Verilog Feature: genvar and loop generate constructs, including name resolution and the implicit localparam that shadows the genvar within a generate loop block.
- Phase Analysis: Elaboration (generate construct processing and name binding) — the error should be detected during elaboration, not parsing or runtime.

### Testcase (Verilog)
```verilog
module top;
    genvar i;
    for (i = 0; i < 1; i = i + 1)
        for (i = 0; i < 1; i = i + 1)
            initial $display("%0d", i);
endmodule
```

### Affected_Files (C/C++)
[]