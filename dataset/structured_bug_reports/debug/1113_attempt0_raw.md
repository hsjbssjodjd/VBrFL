### Summary
vvp crashes with an assertion failure in array.cc: compile_array_alias when handling a single-element unpacked array element used in a concatenation.

### Description
- Observed Behavior: Running the simulation with vvp aborts with the message: "vvp: array.cc:1561: void compile_array_alias(char*, char*, char*): Assertion `mem' failed."
- Verilog Feature: SystemVerilog-style unpacked array of packed vectors, assignment to an unpacked array element, and use of an indexed array element inside a single-element concatenation.
- Phase Analysis: VVP Runtime Execution (the failure occurs in vvp during runtime/bytecode handling, not during iverilog compile, parsing, or elaboration).

### Testcase (Verilog)
```verilog
module top(
  input  wire [48:0] x1,
  output wire [48:0] out
);
  wire [48:0] x17[0:0];
  assign x17[0] = x1;
  assign out = {x17[0]};
endmodule
```

### Affected_Files (C/C++)
["array.cc"]