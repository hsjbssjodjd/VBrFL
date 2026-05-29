### Summary
Verilator crashes with an internal error “No dtype on node with hasDType()” when compiling certain SystemVerilog class constructor usages.

### Description
- Observed Behavior: Compiling the provided code leads to an internal error “No dtype on node with hasDType()” in the regression suite, and a crash when run without --debug.
- Verilog Feature: SystemVerilog classes and constructors, including:
  - Passing a class-scoped enumerator (e.g., Cls::B) to a constructor.
  - Calling a class’s own constructor (new) within a method, passing local fields (clone pattern).
- Phase Analysis: Elaboration/type resolution phase. Parsing succeeds, but the failure occurs during AST typing (DType assignment) while resolving types for class-scoped enums and constructor calls.

### Testcase (Verilog)
```verilog
module top;
  class Cls;
    typedef enum {A = 10, B = 20, C = 30} en_t;
    en_t m_en;
    function new(en_t v);
      m_en = v;
    endfunction
  endclass

  initial begin
    Cls c;
    c = new(Cls::B);
  end
endmodule
```

### Affected_Files (C/C++)
[]