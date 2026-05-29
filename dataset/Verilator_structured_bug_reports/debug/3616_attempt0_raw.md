### Summary
Verilator incorrectly rejects logical conditions involving a class handle when the class type is referenced via a typedef alias, causing type-checking errors during compilation.

### Description
1. Observed Behavior: When a class handle variable declared using a typedef alias is used in logical contexts (e.g., if (c) or !c), Verilator emits errors stating that the logical operator expects a non-complex data type, rejecting the class handle expression.
2. Verilog Feature: SystemVerilog class types used through typedef aliases, and their use in logical expressions (truthiness/null check of class handles, logical NOT).
3. Phase Analysis: The issue occurs during Elaboration (semantic/type checking), not during Parsing or runtime. The parser accepts the code, but the type system incorrectly flags the expression as complex due to the typedef’d class type.

### Testcase (Verilog)
```verilog
module t;
  class C;
  endclass

  typedef C C_t;

  C_t c;

  initial begin
    if (c) $stop;
    if (!c) $stop;
  end
endmodule
```

### Affected_Files (C/C++)
[]