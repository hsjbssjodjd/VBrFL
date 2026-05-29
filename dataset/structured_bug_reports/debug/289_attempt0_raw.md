### Summary
Icarus Verilog miscalculates the bit-width of a packed struct containing an enum when defined in a package, treating it as 0 bits and causing a packed union width mismatch during elaboration.

### Description
- Observed Behavior: When a packed union contains a packed struct with an enum field (typedef enum logic [3:0]) and a packed struct with a logic [3:0] field, the tool reports an elaboration error: "Member el2 of packed union is 4 bits, expecting 0 bits." The struct with the enum is incorrectly sized to 0 bits. The issue only appears when the types are declared inside a package; declaring them at the global scope or using the enum directly in the union avoids the error.
- Verilog Feature: SystemVerilog packages, typedef enum with explicit base type (logic [3:0]), packed struct, packed union, and type sizing of packed aggregates.
- Phase Analysis: Elaboration (type sizing and consistency checking of packed aggregates within unions occurs during elaboration; the error is emitted in the “ELABORATING DESIGN” phase).

### Testcase (Verilog)
```verilog
package pkg;

typedef enum logic [3:0] {
    ABC = 4'h0
} enum_t;

typedef struct packed {
    enum_t item;
} w_enum;

typedef struct packed {
    logic [3:0] item;
} w_logic;

typedef union packed {
    w_enum el1;
    w_logic el2;
} foo_t;

endpackage

import pkg::*;

module main;
    foo_t val;
endmodule
```

### Affected_Files (C/C++)
[]