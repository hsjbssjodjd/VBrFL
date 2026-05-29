### Summary
Verilator falsely treats a packed struct literal’s named member assignment as a concatenation, producing an incorrect WIDTHCONCAT lint warning.

### Description
1. Observed Behavior: When initializing a packed struct with a named member assignment inside a struct literal, Verilator emits a WIDTHCONCAT warning about unsized numbers in concatenations, even though the expression is not a concatenation. The warning appears only for structs with multiple members; single-member structs do not trigger it.
2. Verilog Feature: SystemVerilog packed struct literal with named initializers and default assignment (e.g., `'{ y: expr, default: '0 }`), combined with enum-based shift and bitwise OR in the assigned expression.
3. Phase Analysis: Elaboration (width inference/constant evaluation during lint/AST processing), not parsing or runtime execution.

### Testcase (Verilog)
```verilog
module top;
    typedef enum logic [1:0] { e_0, e_1, e_2, e_3 } enum_e;

    typedef struct packed {
        integer unsigned x;
        integer unsigned y;
    } foo_s;

    localparam foo_s foo = '{
        y: (1 << e_0) | (1 << e_3),
        default: '0
    };
endmodule
```

### Affected_Files (C/C++)
[]