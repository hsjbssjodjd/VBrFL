### Summary
Signed 4-state equality/inequality comparisons incorrectly report a mismatch for non-byte-aligned signed vectors when one operand is read via $fscanf.

### Description
1. Observed Behavior: Comparing a signed vector with all bits set (representing -1) against another signed vector read from a file using $fscanf("%d", ...) yields a mismatch (op !== opref) even though both print as identical bit patterns. This only occurs when the vector width is not a multiple of 8 (e.g., 17 bits) and disappears either when the width is 8 or 16 or when the reference value is assigned directly in the SV code instead of being read from a file.
2. Verilog Feature: 
   - Signed packed vectors (logic signed [W-1:0])
   - 4-state equality/inequality operators (===/!==)
   - File I/O with $fopen/$fscanf using "%d"
3. Phase Analysis: VVP Runtime Execution (simulation runtime). The issue appears to be in runtime handling of $fscanf into signed bit vectors and/or subsequent comparison, likely related to width/sign handling or byte-alignment during value assignment.

### Testcase (Verilog)
```verilog
module top;
  localparam int W = 17;
  wire  signed [W-1:0] op    = {W{1'b1}}; // -1 in two's complement
  logic signed [W-1:0] opref;
  int fdw, fdr;

  initial begin
    // Create the input file with -1 to ensure self-contained repro
    fdw = $fopen("t.txt", "w");
    $fdisplay(fdw, "-1");
    $fclose(fdw);

    // Read back the value and compare
    fdr = $fopen("t.txt", "r");
    void'($fscanf(fdr, "%d", opref));
    #1;
    if (op !== opref) $display("Mismatch: op=%b, opref=%b", op, opref);
    else $display("pass");
    $fclose(fdr);
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]