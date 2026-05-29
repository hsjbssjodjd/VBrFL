### Summary
Verilator incorrectly reports a multi-driven signal when an output port is connected to a concatenation that includes interface modport signals.

### Description
1. Observed Behavior: The linter emits a MULTIDRIVEN warning stating that bits [19:0] of signal data_out have multiple combinational drivers, pointing twice to the same port connection line. Reordering data_out within the concatenation makes the warning disappear, indicating a false positive in driver analysis.
2. Verilog Feature: SystemVerilog interface with modports and a concatenated port connection to a module output (concatenation used as an lvalue for an output port connection).
3. Phase Analysis: Elaboration (netlist and driver analysis during lint-only compilation).
4. Additional Notes: The duplicate “Location of driver” references to the same line suggest the concatenation expansion creates duplicate drivers for the same bits internally when data_out is the leading element.

### Testcase (Verilog)
```verilog
interface test_if;
   logic [1:0] a;
   logic [4:0] b;
   logic       c;
   logic       d;

   modport slave (input  a, input  b, input  c, input  d);
   modport master(output a, output b, output c, output d);
endinterface

module test
  (input  logic [28:0] a,
   output logic [28:0] b);
   always_comb begin
      b = a;
   end
endmodule

module multi_driven
  (input  logic [19:0] data_in,
   output logic [19:0] data_out,
   test_if.slave  test_if_in,
   test_if.master test_if_out);

   test test_inst (
      .a({data_in,
          test_if_in.a,
          test_if_in.b,
          test_if_in.c,
          test_if_in.d}),
      .b({data_out,
          test_if_out.a,
          test_if_out.b,
          test_if_out.c,
          test_if_out.d})
   );
endmodule
```

### Affected_Files (C/C++)
[]