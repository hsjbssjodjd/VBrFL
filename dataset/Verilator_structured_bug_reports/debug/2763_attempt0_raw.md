### Summary
Verilator reports a compile-time error that a UDP primitive lacks a timescale, even though a `timescale directive is present, leading to a false “Timescale missing” error.

### Description
1. Observed Behavior: Verilator emits an error stating “Timescale missing on this module as other modules have it” pointing at a UDP primitive declaration, despite a `timescale 1ns/1ns directive being present in the file containing the primitive. The top module also has a timescale, and passing a global --timescale option does not prevent the error.

2. Verilog Feature: The issue involves the `timescale directive and a user-defined primitive (UDP) with a table; the tool appears not to apply or recognize `timescale for UDP primitives.

3. Phase Analysis: Parsing/Semantic checking phase. The error arises during front-end timescale consistency checks (before elaboration or simulation), as indicated by the compile-time diagnostic.

4. Additional Notes: The error references IEEE 1800-2017 3.14.2.2 about consistent timescales across modules, but the primitive should inherit the compilation unit’s timescale; the tool likely fails to attach the timescale to UDP definitions.

### Testcase (Verilog)
```verilog
`timescale 1ns/1ns

primitive my_udp(q, d, clk);
  output q;
  input d, clk;
  reg q;
  table
    0   r : ? : 0;
    1   r : ? : 1;
    ?   f : ? : -;
  endtable
endprimitive

module top;
  wire q;
  reg d = 0;
  reg clk = 0;
  always #1 clk = ~clk;
  my_udp u0(q, d, clk);
endmodule
```

### Affected_Files (C/C++)
[]