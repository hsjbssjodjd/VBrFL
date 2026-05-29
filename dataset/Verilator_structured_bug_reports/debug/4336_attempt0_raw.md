### Summary
Assigning an associative array literal to a typedef-defined wildcard-indexed type triggers an internal width inference error.

### Description
1. Observed Behavior: Verilator emits an internal error during compilation: “Under node SETWILDCARD has no expected width?? Missing Visitor func?” originating from V3Width.cpp:6237. This occurs when assigning an associative array literal that uses a default assignment to a variable whose type is a typedef of a wildcard-indexed associative array.
2. Verilog Feature: SystemVerilog typedef of an associative array with wildcard index [*], and an associative array assignment pattern including a default value and mixed key types (string and numeric).
3. Phase Analysis: Elaboration/width inference phase (V3Width pass), i.e., during elaboration rather than parsing or runtime.

### Testcase (Verilog)
```verilog
module t;
    typedef string dict_t [*];
    dict_t b = '{default: "nope", "BBBBB": "fooing", 23'h434343: "baring"};
endmodule
```

### Affected_Files (C/C++)
["V3Width.cpp"]