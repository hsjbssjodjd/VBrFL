### Summary
Specializing a SystemVerilog class with the same class as a type parameter causes a compile-time “duplicate parameter connection” error.

### Description
1. Observed Behavior: Verilator reports an error “Duplicate parameter connection: '__paramNumber1'” when a class is specialized using the same class as its type parameter (nested specialization of the same class). The error points to both the outer and inner specializations.
2. Verilog Feature: SystemVerilog class type parameters and class specialization (nested type parameterization with the same class).
3. Phase Analysis: Elaboration — the failure occurs during type parameter binding/specialization resolution, not during parsing or runtime.

### Testcase (Verilog)
```verilog
module top;

  class my_class #(type t = bit);
  endclass

  my_class#(my_class#(bit)) mc;

endmodule
```

### Affected_Files (C/C++)
[]