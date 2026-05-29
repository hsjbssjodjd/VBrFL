### Summary
Compiling a SystemVerilog class whose function returns a class-local typedef struct causes Verilator to generate C++ headers that reference a missing file, resulting in a C++ compilation failure.

### Description
1. Observed Behavior: Verilator successfully parses and emits generated C++ files, but the subsequent C++ compilation fails with a fatal error due to a missing header file: a generated header (Vtest___024unit__03a__03asome_class__Vclpkg.h) includes Vtest___024unit__03a__03asome_class.h, which was not generated.
2. Verilog Feature: SystemVerilog class containing a typedef struct declared inside the class, with a class function returning that local typedef type.
3. Phase Analysis: Elaboration (code generation). The parser succeeds; the inconsistency occurs during elaboration/code emission, leading to invalid C++ output and a downstream compilation failure.

### Testcase (Verilog)
```verilog
// SystemVerilog
class some_class;

  typedef struct {
    string some_field;
  } some_struct;

  function some_struct some_func();
  endfunction

endclass
```

### Affected_Files (C/C++)
["Vtest__Syms.h", "Vtest.cpp", "Vtest__ALL.cpp", "Vtest___024unit__03a__03asome_class__Vclpkg.h", "Vtest___024unit__03a__03asome_class.h"]