### Summary
Elaboration fails and asserts when connecting ports that are single-element unpacked arrays (e.g., [0:0]) in SystemVerilog modules.

### Description
1. Observed Behavior: When a module port is an unpacked array with a single element ([0:0]) and it is connected at instantiation, the compiler reports "Array ... needs an array index here" and "Failed to elaborate port expression," followed by an assertion failure in elaborate.cc:1649 (prts[0]->unpacked_dimensions()==0), resulting in an abort.
2. Verilog Feature: SystemVerilog unpacked array ports, specifically single-element unpacked arrays (dimension [0:0]) with types like logic [7:0] a [0:0].
3. Phase Analysis: Elaboration. The errors explicitly indicate a failure during port expression elaboration and the assertion is in elaborate.cc, which handles elaboration.

### Testcase (Verilog)
```verilog
module m(
    input  logic [7:0] a [0:0],
    output logic [7:0] b [0:0]
);
endmodule

module top;
    logic [7:0] a [0:0];
    logic [7:0] b [0:0];
    m u(.a(a), .b(b));
endmodule
```

### Affected_Files (C/C++)
["elaborate.cc"]