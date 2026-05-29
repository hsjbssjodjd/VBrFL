### Summary
Verilator hangs in an infinite loop during verilating when the design module has only output ports and the command includes both --sc and --trace.

### Description
1. Observed Behavior: Verilator does not complete and appears to loop indefinitely (hang) when invoked on a design where the top module declares only outputs, if both SystemC generation (--sc) and waveform tracing (--trace) are requested.
2. Verilog Feature: A module consisting exclusively of output ports driven by continuous assignments (constants).
3. Phase Analysis: Elaboration. The hang occurs during the verilator executable’s processing (prior to any compiled simulation), likely in the SystemC/tracing elaboration or netlist scheduling phase, not during parsing or runtime execution.

### Testcase (Verilog)
```verilog
module top(
    output [2:0] id0,
    output [2:0] id1
);
assign id0 = 3;
assign id1 = 0;
endmodule
```

### Affected_Files (C/C++)
[]