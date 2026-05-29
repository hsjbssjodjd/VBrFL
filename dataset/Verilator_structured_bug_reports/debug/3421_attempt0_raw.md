### Summary
Verilator develop-v5 emits a deprecation warning for the legacy "/*verilator clock_enable*/" comment attribute in third-party code, causing extended tests to fail, though this directive was expected to be ignored for backward compatibility.

### Description
1. Observed Behavior: Running extended tests on the develop-v5 branch with the verilator submodule at develop-v5 HEAD produces a Warning-DEPRECATED for a declaration annotated with "/*verilator clock_enable*/". This unexpected deprecation causes the test suite to fail (warnings treated as failures), despite prior agreement that this directive should be ignored for backward compatibility.
2. Verilog Feature: SystemVerilog logic declaration annotated with a Verilator-specific comment-based attribute: "/*verilator clock_enable*/".
3. Phase Analysis: Parsing phase. The warning arises when the front-end scans and interprets Verilator-specific pragmas/annotations within comments during source parsing.

### Testcase (Verilog)
```verilog
module top;
    logic en_ff /*verilator clock_enable*/;
endmodule
```

### Affected_Files (C/C++)
[]