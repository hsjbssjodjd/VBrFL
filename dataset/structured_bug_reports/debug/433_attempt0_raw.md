### Summary
SystemVerilog queue method pop_back called without using its return value is misclassified as a task enable, causing a compile-time error.

### Description
- Observed Behavior: When invoking a queue method pop_back() as a standalone statement (without assigning its return value), the compiler reports: "Enable of unknown task '__current_scopes.pop_back'." Assigning the return value (e.g., a = __current_scopes.pop_back();) works correctly.
- Verilog Feature: SystemVerilog queue methods (pop_back) and function-call-as-statement semantics where the return value may be ignored.
- Phase Analysis: Elaboration (name resolution/semantic analysis of statements), where the method call is incorrectly treated as a task enable rather than a function call with an ignored return value.

### Testcase (Verilog)
```verilog
module top;
  int q[$];
  initial begin
    q.pop_back();
  end
endmodule
```

### Affected_Files (C/C++)
[]