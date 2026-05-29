### Summary
Compiling a SystemVerilog enum with wildcard bits used alongside a “case inside” triggers an internal error in Verilator: “V3Number toUInt with 4-state”.

### Description
1. Observed Behavior: Verilator terminates with an internal error: “toUInt with 4-state 3'bz” originating from V3Number.cpp:905, pointing to an enum value defined with a wildcard bit (e.g., 3'b00?) in top.sv.
2. Verilog Feature: SystemVerilog enum with 4-state logic literals containing unknown/wildcard (‘?’) bits, used in conjunction with a unique case ... inside statement.
3. Phase Analysis: Elaboration/constant evaluation phase. The error arises during compile-time processing of numeric constants (V3Number) rather than during parsing or runtime execution.

### Testcase (Verilog)
```verilog
package P;
  typedef enum logic [2:0] {
    A0 = 3'b000,
    AX = 3'b00?
  } E;
endpackage

module top;
  P::E stash;
  always_comb
    unique case (stash) inside
      P::A0: ;
      default: ;
    endcase
endmodule
```

### Affected_Files (C/C++)
["V3Number.cpp"]