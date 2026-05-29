### Summary
Icarus Verilog incorrectly evaluates $bits on a signal declared inside a named generate block when used in a constant expression for a net width, resulting in a zero-bit declaration.

### Description
- Observed Behavior: When declaring a wire with a width derived from $bits(blk.w) where blk.w is declared inside a named generate block, Icarus Verilog sets the width to 0 bits (e.g., y: xx (0 bits)). In contrast, using $bits(blk.w) in a runtime $display correctly reports 8 bits, and using $bits(x) on a directly declared wire works as expected.
- Verilog Feature: SystemVerilog $bits system function; named generate block with hierarchical reference (blk.w); use of $bits in a constant expression for range declaration.
- Phase Analysis: Elaboration. The bug appears during constant expression evaluation and width computation for declarations, specifically resolving $bits on generate-block items, not during parsing or VVP runtime execution (where $display evaluates correctly).

### Testcase (Verilog)
```verilog
module top;
    parameter ENABLE = 1;
    if (ENABLE) begin : blk
        wire [7:0] w;
    end
    wire [$bits(blk.w)-1:0] y;
    initial begin
        $display("blk.w bits: %0d", $bits(blk.w));
        $display("y bits: %0d", $bits(y));
    end
endmodule
```

### Affected_Files (C/C++)
[]