### Summary
Enabling --debug on develop-v5 causes an Internal Error during Verilator compilation (verilation) when processing the BlackParrot design.

### Description
- Observed Behavior: When running Verilator with --debug (and --gdbbt), the tool aborts with an Internal Error: “V3OrderGraph.h:84: Must not be null” and prints a vertex pointer, then exits with “Internal Error: Aborting since under --debug.” Without --debug, the project builds and runs successfully.
- Verilog Feature: Not tied to a single specific construct; the failure occurs in the internal order graph machinery likely related to combinational dependency ordering (e.g., always_comb and related combinational logic analysis). Triggered specifically by debug mode.
- Phase Analysis: RTL Optimization (internal ordering/dependency analysis during compilation, not parsing, elaboration, or runtime execution).

### Testcase (Verilog)
```verilog
module top;
    function automatic [31:0] f(input [31:0] x);
        f = x + 1;
    endfunction
    logic [31:0] a, b;
    always_comb b = f(a);
    always_comb a = b;  // Combinational dependency cycle to exercise order graph
endmodule
```

### Affected_Files (C/C++)
["V3OrderGraph.h", "V3Ast.cpp", "V3StatsReport.cpp"]