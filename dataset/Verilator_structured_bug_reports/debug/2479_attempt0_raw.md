### Summary
Compiling Verilator --protect_lib generated SystemVerilog in Cadence Xcelium fails with a parsing error due to use of the unsupported "edge(...)" event in an always block sensitivity list.

### Description
1. Observed Behavior: Cadence Xcelium's xmvlog reports "*E,NSEDGE: Edge event 'edge' is not supported currently" when compiling generated code that contains "always @(edge(clk), edge(resetn))".
2. Verilog Feature: SystemVerilog always block event control sensitivity list using the generic "edge(signal)" event; the simulator expects explicit "posedge" or "negedge".
3. Phase Analysis: Parsing. The error is emitted by the simulator during the parsing/lexing of the SystemVerilog source produced by Verilator's --protect_lib feature.

### Testcase (Verilog)
```verilog
module top(input logic clk, input logic resetn);
    always @(edge(clk), edge(resetn)) begin
        // body intentionally empty
    end
endmodule
```

### Affected_Files (C/C++)
["src/V3ProtectLib.cpp"]