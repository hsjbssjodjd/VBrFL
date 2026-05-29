### Summary
Verilator reports a false TIMESCALEMOD error when compiling multiple Verilog sources with the --timescale option, incorrectly detecting inconsistent timescales across modules (including those from non-generated or not-found instances).

### Description
1. Observed Behavior:
   - When compiling multiple Verilog files with the --timescale (or --timescale-override) command-line option, even though none of the files contain a `timescale directive, Verilator emits:
     - %Error-TIMESCALEMOD: Timescale missing on this module as other modules have it.
   - The reported locations can vary with source file order, and removing the --timescale option avoids the error.
   - The error indicates one module is treated as having a timescale while another is treated as missing it, despite both lacking explicit `timescale directives and the CLI option intended to apply globally.

2. Verilog Feature:
   - Timescale handling: `timescale directive semantics and the --timescale/--timescale-override CLI options.
   - Module instantiation and generate constructs (non-elaborated generate branches referencing not-found modules may contribute, per issue title).

3. Phase Analysis:
   - Elaboration: The issue arises during front-end elaboration or module hierarchy/timeunit assignment, where Verilator decides per-module timescales post-parsing. It is not a runtime or optimization issue.

4. You do not need to include reproduction steps.

### Testcase (Verilog)
```verilog
// Minimal structure: multiple modules, no `timescale directive.
// Compile with Verilator using --timescale (e.g., --timescale 1ns/1ps) across multiple sources.

// File: a.v
module submod;
endmodule

// File: b.v
module top;
    // Non-generated reference to an undefined module; should be ignored by elaboration.
    // This pattern has been associated with TIMESCALEMOD mis-detection.
    if (0) begin : g1
        undefined_mod u0(); // Not elaborated
    end

    // Normal instantiation
    submod u1();
endmodule
```

### Affected_Files (C/C++)
["/home/kaleb/dev/cocotb/cocotb/share/lib/verilator/verilator.cpp"]