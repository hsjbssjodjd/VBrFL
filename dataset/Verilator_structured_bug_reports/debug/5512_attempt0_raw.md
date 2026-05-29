### Summary
Verilator crashes with an internal error when initializing nested structs using a 'default' assignment pattern with a typedef'd enum type.

### Description
1. Observed Behavior: The compiler reports an internal error (crash) during compilation when initializing a complex, nested SystemVerilog struct using a 'default' assignment pattern with an enumerated reset value.
2. Verilog Feature: SystemVerilog typedef enum within nested typedef struct (packed) and assignment pattern initialization using the 'default' key, including a typed pattern (type' '{...}).
3. Phase Analysis: Elaboration (frontend AST processing and constant evaluation of aggregate assignment patterns), not runtime execution.

### Testcase (Verilog)
```verilog
module top;
    typedef enum logic [1:0] {RESET = 2'b00, RUN = 2'b01} state_e;

    typedef struct packed {
        state_e a;
        state_e b;
    } inner_t;

    typedef struct packed {
        inner_t x;
        inner_t y;
    } outer_t;

    // Nested struct initialization using 'default' with a custom enum type
    outer_t o = '{default: inner_t'{default: RESET}};
endmodule
```

### Affected_Files (C/C++)
[]