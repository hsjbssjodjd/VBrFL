### Summary
FST tracing ignores --main-top-name "-" and leaves a visible top-level scope, unlike VCD tracing where the top module is hidden.

### Description
1. Observed Behavior: When generating FST traces with --trace-fst, using --main-top-name "-" does not fully hide the top module; a top-level scope remains visible in the trace viewer. In contrast, VCD traces created with --trace correctly hide the top-level module.
2. Verilog Feature: Use of $dumpfile and $dumpvars system tasks within an initial block to produce waveform traces.
3. Phase Analysis: VVP Runtime Execution (trace generation/runtime emission behavior).

### Testcase (Verilog)
```verilog
module tb;
    wire a = 1'b0;
    initial begin
        $dumpfile("dump.vcd");
        $dumpvars;
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]