### Summary
Constraints on string-indexed associative arrays cause inconsistent AST node types for nodep->bitp(), leading to incorrect handling of string index width during randomization.

### Description
1. Observed Behavior: In constraint expressions involving associative arrays with string indices, the AST node type returned by nodep->bitp() varies depending on context: inside a foreach loop it is VARREF, while with a direct string index it is CVTPACKSTRING. This inconsistency causes incorrect handling of the string index width in the randomization pass.
2. Verilog Feature: SystemVerilog associative arrays indexed by strings and constraint blocks (including foreach constraints).
3. Phase Analysis: Elaboration (specifically within Verilator’s V3Randomize pass that processes constraints and randomization).

### Testcase (Verilog)
```verilog
class AssocArrayIntegral;
    rand int str_index [string];

    constraint c1 {
        foreach (str_index[i]) str_index[i] > 10;
    }
    constraint c2 {
        str_index["key1"] == 100;
    }
endclass

module top;
    initial begin
        AssocArrayIntegral a = new;
        void'(a.randomize());
    end
endmodule
```

### Affected_Files (C/C++)
["V3Randomize.cpp"]