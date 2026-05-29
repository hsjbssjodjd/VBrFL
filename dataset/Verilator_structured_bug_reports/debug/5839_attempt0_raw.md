### Summary
Assignment pattern literals used directly as function arguments are rejected with an UNSUPPORTED error during compilation.

### Description
1. Observed Behavior: The compiler emits an error: "%Error-UNSUPPORTED: t/t_0.v:29:19: Unsupported/Illegal: Assignment pattern member not underneath a supported construct: ARG" when passing a SystemVerilog assignment pattern (e.g., '{"n1","n2"}') as a function argument.
2. Verilog Feature: SystemVerilog assignment pattern used for struct initialization, specifically when the pattern is provided directly in a function/method call argument list.
3. Phase Analysis: Elaboration. Parsing succeeds, but the elaboration/type-resolution phase rejects the assignment pattern in the argument context (ARG).

### Testcase (Verilog)
```verilog
module top;
  typedef struct {
    string name1;
    string name2;
  } names_t;

  function void f(names_t item);
  endfunction

  initial begin
    f('{"n1","n2"});  // Assignment pattern as function argument
  end
endmodule
```

### Affected_Files (C/C++)
[]