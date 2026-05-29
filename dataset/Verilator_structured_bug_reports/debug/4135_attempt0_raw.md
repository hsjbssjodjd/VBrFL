### Summary
Verilator generates invalid SystemC code for port-to-port assignments, using a wide-signal copy macro on sc_out<sc_bv<>> instead of a direct assignment.

### Description
1. Observed Behavior: The generated SystemC C++ contains a faulty line that uses VL_ASSIGN_SWW with sc_out<sc_bv<>> arguments:
   VL_ASSIGN_SWW(91, vlSelf->d_rn_req_q_data2_o, vlSelf->d_rn_req_q_data_o);
   This treats the right-hand side sc_out as an array of words, leading to invalid indexing and incorrect code that should instead use sc_out assignment (operator=) or write/read.
2. Verilog Feature: Continuous assignment between wide vector output ports (e.g., assign out2 = out1; where both are 91-bit outputs).
3. Phase Analysis: Elaboration (code generation), where Verilator decides how to emit SystemC assignments for wide signals and incorrectly selects a macro intended for copying from packed word arrays instead of using SystemC port assignment.

### Testcase (Verilog)
```verilog
module top (
    input  [90:0] in,
    output [90:0] out1,
    output [90:0] out2
);
    assign out1 = in;
    assign out2 = out1;  // Triggers port-to-port wide assignment in SystemC codegen
endmodule
```

### Affected_Files (C/C++)
[]