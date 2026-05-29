### Summary
Icarus Verilog development builds crash with an assertion failure when a module containing a specify block with specparam delay triplets is instantiated more than once.

### Description
- Observed Behavior: Compiling a design that instantiates a module (containing specparam declarations of min:typ:max delay values in a specify block) more than once produces warnings about "choosing typ expression" followed by an assertion failure: "../source/net_design.cc:700: failed assertion param_type". The stable v11 release compiles the same code without error.
- Verilog Feature: specify blocks with specparam declarations using min:typ:max delay expressions (e.g., (0.01:0.01:0.01)) inside a module.
- Phase Analysis: Elaboration. The failure occurs during netlist/design elaboration (net_design.cc) after parsing, when handling specparam delay types and multiple instances of the enclosing module.

### Testcase (Verilog)
```verilog
module Buffer(output Y, input A);
  assign Y = A;
  specify
    specparam tpd = (0.01:0.01:0.01);
  endspecify
endmodule

module top;
  wire a, y1, y2;
  Buffer b1(.Y(y1), .A(a));
  Buffer b2(.Y(y2), .A(a));
endmodule
```

### Affected_Files (C/C++)
["../source/net_design.cc"]