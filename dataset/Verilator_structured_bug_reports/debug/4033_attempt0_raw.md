### Summary
With --assert enabled, Verilator falsely reports a LATCH warning for an always_comb block using a unique if ... else if ... else chain.

### Description
1. Observed Behavior: When running Verilator with --lint-only --assert on a SystemVerilog always_comb block that uses a unique if followed by an else if and a final else, the linter emits a %Warning-LATCH claiming not all control paths assign the output, and exits due to the warning. This is a false positive; removing --assert or the else if avoids the warning.

2. Verilog Feature: SystemVerilog always_comb procedural block with a unique if/else-if/else conditional chain; interaction with SystemVerilog Assertions instrumentation enabled by --assert.

3. Phase Analysis: Elaboration (static lint/dataflow analysis). The issue appears during Verilator’s assertion instrumentation and subsequent combinational assignment coverage analysis, not during parsing or simulation runtime.

### Testcase (Verilog)
```verilog
module top(input logic in, output logic out);
    always_comb begin
        unique if (in)
            out = 1'b1;
        else if (!in)
            out = 1'b0;
        else
            out = 1'b1;
    end
endmodule
```

### Affected_Files (C/C++)
[]