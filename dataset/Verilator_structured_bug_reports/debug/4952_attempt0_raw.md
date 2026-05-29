### Summary
Verilator emits invalid C++ when assigning a null handle to a class-typed field within a struct literal, causing a C++ compile-time error.

### Description
1. Observed Behavior: When returning a struct literal that assigns null to a class handle field (e.g., return '{null, 42};), Verilator generates C++ code that incorrectly casts VlNull to a CData (bool). This results in a C++ compilation error: “could not convert (CData)VlNull{} to VlClassRef<...>”.
2. Verilog Feature: SystemVerilog class handles inside a typedef struct, with a struct literal/aggregate assignment using the null handle literal (null).
3. Phase Analysis: Elaboration (code generation) — the error manifests during host C++ compilation due to incorrect generated code, not during parsing or runtime execution.

### Testcase (Verilog)
```verilog
module test;
  class foo;
  endclass

  typedef struct {
    foo obj;
    int number;
  } test_s;

  function automatic test_s test_f();
    return '{null, 42};
  endfunction

  initial begin
    test_s result;
    result = test_f();
    $display("%p", result);
    $finish();
  end
endmodule
```

### Affected_Files (C/C++)
["Vtest__ALL.cpp", "Vtest_test__DepSet_hf6ea26bd__0__Slow.cpp"]