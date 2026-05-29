### Summary
Implicit generate block names (genblkN) are assigned incorrectly for unnamed blocks: if/else chains do not share the same name and nested scopes do not reset numbering, causing non-compliant genblk numbering.

### Description
- Observed Behavior: Unnamed generate blocks created by top-level conditional constructs are numbered incorrectly. In an if/else-if/else chain, each branch is given a different genblk number instead of all branches sharing the same implicit name (genblk1). Additionally, nested unnamed generate blocks continue numbering from the outer scope instead of resetting within each nested scope (e.g., inner blocks should be genblk1 and genblk2 relative to their local scope).
- Verilog Feature: SystemVerilog implicit generate constructs and the standard-required implicit naming of unnamed generate blocks (genblkN) for conditional (if/else, case) generate regions and nested scopes.
- Phase Analysis: Elaboration (the issue arises when the compiler assigns implicit names to unnamed generate blocks during elaboration).

### Testcase (Verilog)
```verilog
module top;
    parameter P = 2;

    // Unnamed generate blocks from an if/else chain should share the same implicit name (genblk1).
    if (P == 1) integer w = 1;
    else if (P == 2) integer x = 2;
    else if (P == 3) integer y = 3;
    else             integer z = 9;

    // Nested unnamed generate blocks should reset numbering within the inner scope.
    if (1) begin
        wire B = 1'b1;
        if (1) begin
            wire C = 1'b1;
        end
        if (1) begin
            wire D = 1'b1;
        end
    end
endmodule
```

### Affected_Files (C/C++)
[]