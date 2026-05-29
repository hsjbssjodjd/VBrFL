### Summary
Verilator reports an internal error when compiling a design where a module with inout ports is prevented from being inlined.

### Description
1. Observed Behavior:
   - Verilator aborts with an internal error: "Consumer doesn't match lhs of assign" originating from V3Gate.cpp:1103 when a module containing an inout port is marked with the no_inline_module metacomment.
   - Compiling with -Od (disabling dedupe optimization) avoids the internal error, but the resulting simulation behavior is incorrect.

2. Verilog Feature:
   - Involves modules with inout ports and tri-state behavior using 'z in continuous assignments.
   - Triggered specifically when the module is not inlined via the metacomment /*verilator no_inline_module*/.

3. Phase Analysis:
   - RTL Optimization phase. The error originates from V3Gate (V3Gate.cpp) and is influenced by the dedupe optimization pass; parsing and elaboration complete successfully prior to this failure.

### Testcase (Verilog)
```verilog
module io /*verilator no_inline_module*/ (input wire A, input wire OE, inout wire Z, output wire Y);
    assign Z = OE ? A : 1'bz;
    assign Y = Z;
endmodule

module top;
    wire A   = 1'b0;
    wire B   = 1'b1;
    wire SEL1 = 1'b1;
    wire SEL2 = 1'b0;
    wire Z;
    wire Y1, Y2;

    io io1(.A(A), .OE(SEL1), .Z(Z), .Y(Y1));
    io io2(.A(B), .OE(SEL2), .Z(Z), .Y(Y2));
endmodule
```

### Affected_Files (C/C++)
["V3Gate.cpp"]