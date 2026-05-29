### Summary
Verilator incorrectly issues %Warning-WIDTHEXPAND for the logical shift operator (<<) and sometimes fails to report width truncation (loss of precision) in shift expressions.

### Description
1. Observed Behavior: Verilator’s linting reports spurious width expansion warnings (%Warning-WIDTHEXPAND) for logical shift operations (<<), and conversely fails to warn about actual width mismatches that cause loss of precision when the shifted result is assigned to a narrower destination.
2. Verilog Feature: Shift operators (<< and possibly >>>) and expression width determination in assignments, including handling of unsized constants as shift amounts.
3. Phase Analysis: Elaboration (expression width inference and static lint checks during compilation).

### Testcase (Verilog)
```verilog
module top;
    // Spurious WIDTHEXPAND on logical shift with unsized shift amount
    wire [3:0] a = 4'hF;
    wire [3:0] y1;
    assign y1 = a << 1;

    // Missing loss-of-precision warning: result (8 bits) assigned to 4-bit wire
    wire [3:0] y2;
    assign y2 = 8'hAA << 1;
endmodule
```

### Affected_Files (C/C++)
[]