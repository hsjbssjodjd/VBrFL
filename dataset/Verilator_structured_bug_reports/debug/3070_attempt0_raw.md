### Summary
The "Multiple top level modules" warning prints its main message to stderr but prints the associated context lines to stdout, resulting in mixed-stream output.

### Description
1. Observed Behavior: When Verilator encounters multiple candidate top-level modules, it emits the primary warning to stderr, but the related context (e.g., listing each top module and its source location) is written to stdout. This inconsistency causes issues when capturing warnings via stderr only.
2. Verilog Feature: Module declarations and top-level module detection (multiple top-level modules without a single root).
3. Phase Analysis: Elaboration phase (link-level processing and top-module selection).

### Testcase (Verilog)
```verilog
module A;
endmodule

module B;
endmodule
```

### Affected_Files (C/C++)
["src/V3LinkLevel.cpp"]