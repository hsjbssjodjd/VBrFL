### Summary
Verilator incorrectly numbers unnamed generate blocks (genblk<n>) when named generate blocks are present, resulting in non-IEEE-compliant hierarchical names.

### Description
1. Observed Behavior: Unnamed generate blocks are assigned genblk<n> names based on counting only unnamed constructs, causing the numbering to skip over named generate constructs. For example, in a sequence of four generate constructs where the third is named, the fourth unnamed block is labeled genblk3 instead of genblk4.
2. Verilog Feature: Generate constructs (for-generate blocks) and external names for unnamed generate blocks as defined by IEEE 1800-2012 section 27.6.
3. Phase Analysis: Elaboration (assignment of generate construct numbering and hierarchical naming during expansion of generate blocks).

### Testcase (Verilog)
```verilog
module top;
    genvar i;

    for (i = 0; i < 1; i++) begin
        wire a;
    end

    for (i = 0; i < 1; i++) begin
        wire b;
    end

    for (i = 0; i < 1; i++) begin : Custom3
        wire c;
    end

    for (i = 0; i < 1; i++) begin
        wire d;
    end
endmodule
```

### Affected_Files (C/C++)
[]