### Summary
Verilator incorrectly reports an ENUMVALUE error for an enum-typed parameter overridden with a proper type cast during module instantiation.

### Description
1. Observed Behavior: When instantiating a module and overriding an enum-typed parameter using a SystemVerilog type cast (letters'(0)), Verilator emits %Error-ENUMVALUE claiming an implicit conversion from logic[1:0] to the enum type. The diagnostic points to the parameter declaration in the module definition rather than the instantiation site, despite the override using an explicit cast.
2. Verilog Feature: SystemVerilog typedef enum, typed module parameters, and type casting with type'(expr) in parameter overrides.
3. Phase Analysis: Elaboration (type checking and parameter override binding), not parsing or runtime.

### Testcase (Verilog)
```verilog
typedef enum logic [1:0] {A, B, C, D} letters;

module my_module
  #(parameter letters LETTER = letters'(0)) ();
endmodule

module tb;
  my_module #(.LETTER(letters'(0))) dut ();
endmodule
```

### Affected_Files (C/C++)
[]