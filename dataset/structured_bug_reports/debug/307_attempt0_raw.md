### Summary
Assigning to a nested field within a packed struct port fails during elaboration with an undefined net error.

### Description
1. Observed Behavior: When compiling a module that assigns one nested struct field to another (e.g., b2out.b1.b = b2in.b1.b), Icarus Verilog reports “error: Net b2out.b1.b is not defined in this context.” The debug output shows failed symbol resolution for the nested field path during elaboration.
2. Verilog Feature: SystemVerilog typedef packed structs with nested structs, field selection, and continuous assignment to struct fields.
3. Phase Analysis: Elaboration. Parsing succeeds, but the elaborator fails to resolve the nested struct field reference on a port signal.

### Testcase (Verilog)
```verilog
typedef struct packed {
    logic b;
} single_bit;

typedef struct packed {
    single_bit b1;
    single_bit b2;
} two_bits;

module top(input two_bits in, output two_bits out);
    assign out.b1.b = in.b1.b;
endmodule
```

### Affected_Files (C/C++)
[]