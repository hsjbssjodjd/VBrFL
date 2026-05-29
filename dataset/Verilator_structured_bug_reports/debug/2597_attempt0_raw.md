### Summary
Verilator 4.100 mis-evaluates SystemVerilog type casts in constant expressions, causing enum values to be computed incorrectly and reported as overlapping.

### Description
1. Observed Behavior: Compiling the provided code in Verilator 4.100 triggers an "Overlapping enumeration value" error for an enum member that should have a distinct value; earlier Verilator versions (e.g., 4.038) compile the same code without error.
2. Verilog Feature: SystemVerilog type casts (type'(expr)) and enumerations with a fixed-width base type, combined with unsized hex literals and right-shift operations inside constant expressions.
3. Phase Analysis: Elaboration (constant folding/semantic evaluation of enum values), not parsing or runtime execution.

### Testcase (Verilog)
```verilog
module top;
  typedef logic [9:0] apb_offset_t;
  typedef enum apb_offset_t {
    APB_OFFSET_DEBUG_DBGWVR0_EL1    = apb_offset_t'('h004 >> 2),
    APB_OFFSET_DEBUG_DBGWVR0_EL1_H1 = apb_offset_t'('h804 >> 2)
  } apb_offset_debug_enum;
endmodule
```

### Affected_Files (C/C++)
[]