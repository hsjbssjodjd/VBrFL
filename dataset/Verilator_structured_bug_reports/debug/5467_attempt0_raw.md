### Summary
A non-parameterized SystemVerilog class is incorrectly accepted with parameter specialization (using #(...)) when referencing a scoped typedef for a localparam, and no error is reported.

### Description
1. Observed Behavior: Verilator accepts code that specializes a non-parameterized class with parameters using the #(...) syntax when accessing a typedef within the class via scope resolution (::). The compilation proceeds without any diagnostic, even though the class does not declare parameters and the specialization is illegal.
2. Verilog Feature: SystemVerilog class declarations, scoped typedefs within classes, scope resolution operator (::), parameterized class specialization syntax (#(...)), and localparam with explicit type from a class typedef.
3. Phase Analysis: Elaboration. The parser can syntactically recognize the specialization form, but the semantic/type-checking phase should detect that the referenced class has no parameters and emit an error; this check appears to be missing.

### Testcase (Verilog)
```verilog
module top;
  class C;
    typedef bit t;
  endclass
  localparam C#(1)::t P = 1'b1;
endmodule
```

### Affected_Files (C/C++)
[]