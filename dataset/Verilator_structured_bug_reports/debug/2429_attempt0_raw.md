### Summary
Waiver entries auto-generated for multiline warnings (such as VARHIDDEN) are incorrect, failing to match due to extra location lines in the diagnostic.

### Description
1. Observed Behavior: When Verilator emits a multiline warning (e.g., VARHIDDEN), the generated waiver file contains an incorrect entry that does not properly match the warning because the diagnostic includes an additional “Location of original declaration” line. Users report that manually truncating the message and adding a wildcard fixes the mismatch, suggesting the generator should account for multiline warnings.
2. Verilog Feature: SystemVerilog parameter name hiding across scopes (a module-level parameter overshadowing a package-level parameter).
3. Phase Analysis: Elaboration (symbol resolution and scope checking), where name hiding is detected and the diagnostic is produced.

### Testcase (Verilog)
```verilog
package apu_core_package;
  parameter int WAPUTYPE = 0;
endpackage

module top;
  import apu_core_package::*;
  parameter int WAPUTYPE = 0;
endmodule
```

### Affected_Files (C/C++)
[]