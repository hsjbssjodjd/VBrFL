### Summary
Icarus Verilog 11.0 crashes with an assertion failure in elab_net.cc when elaborating a module instance that connects a single array element to an unpacked array port.

### Description
1. Observed Behavior: The compiler aborts with an assertion failure: "assert: elab_net.cc:1028: failed assertion sig" when compiling the provided code under -g2012.
2. Verilog Feature: SystemVerilog unpacked array ports and positional port connections; specifically, connecting a single element (e.g., E[0]) to a port declared as an unpacked array (e.g., input [WIDTH-1:0] x [2:0]).
3. Phase Analysis: Elaboration. The error originates from elab_net.cc during net/port elaboration rather than parsing or runtime execution.

### Testcase (Verilog)
```verilog
module sub #(parameter WIDTH=8) (
    input  [WIDTH-1:0] x [2:0],
    output [WIDTH-1:0] y
);
    assign y = 2 * x[2];
endmodule

module top;
    localparam WIDTH = 8;
    wire [WIDTH-1:0] E [3:0];
    wire [WIDTH-1:0] Y;
    // Incorrectly connect a single element to an unpacked array port
    sub #(.WIDTH(WIDTH)) m1(E[0], Y);
endmodule
```

### Affected_Files (C/C++)
["elab_net.cc"]