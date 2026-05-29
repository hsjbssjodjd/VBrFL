### Summary
Compiler incorrectly reports that an assignment requires an explicit cast when assigning between identical SystemVerilog enum types defined in a package.

### Description
- Observed Behavior: The compiler emits the error "This assignment requires an explicit cast" for an assignment where both the source and destination are the same typedef enum type from a package.
- Verilog Feature: SystemVerilog package-scoped typedef enum (typedef enum logic [1:0]) and scoped type usage/import (pkg1::reg_t, import pkg1::*), assignment in an always_comb block.
- Phase Analysis: Elaboration (semantic/type checking during compilation).

### Testcase (Verilog)
```verilog
package pkg1;
  typedef enum logic [1:0] {
    R0 = 2'b00,
    R1 = 2'b01,
    R2 = 2'b10,
    R3 = 2'b11
  } reg_t;
endpackage

module test(input pkg1::reg_t r1);
  import pkg1::*;
  reg_t r2;
  always_comb r2 = r1;
endmodule
```

### Affected_Files (C/C++)
[]