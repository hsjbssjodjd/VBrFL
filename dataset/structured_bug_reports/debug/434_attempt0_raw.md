### Summary
SystemVerilog void cast of a function call results in a parser syntax error.

### Description
- Observed Behavior: The compiler reports a syntax error when encountering the expression void'(a_fn()).
- Verilog Feature: SystemVerilog type casting using void'(...) to discard a function’s return value.
- Phase Analysis: Parsing

### Testcase (Verilog)
```verilog
module m;
  function int a_fn();
    return 1;
  endfunction
  initial begin
    void'(a_fn());
  end
endmodule
```

### Affected_Files (C/C++)
[]