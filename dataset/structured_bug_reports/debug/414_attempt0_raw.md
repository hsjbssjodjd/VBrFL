### Summary
Icarus Verilog lacks support for the SystemVerilog string method atoi(), causing a compile-time error when invoked.

### Description
- Observed Behavior: The compiler reports an error: "No function named a.atoi found in this context" when attempting to call the method atoi() on a string variable.
- Verilog Feature: SystemVerilog string built-in method string.atoi() for converting a string to an integer.
- Phase Analysis: Elaboration — the code parses, but name resolution/type checking for the string method fails during semantic analysis.

### Testcase (Verilog)
```verilog
module top;
  string a;
  initial begin
    a = "123";
    $display("%0d", a.atoi());
  end
endmodule
```

### Affected_Files (C/C++)
[]