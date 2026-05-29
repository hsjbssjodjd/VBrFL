### Summary
Generated C++ trace API methods are omitted when tracing is disabled, causing build failures in client code expecting a stable interface.

### Description
1. Observed Behavior: When Verilator is run without --trace or --trace-fst, the generated top-level C++ class omits the trace()-related API. Client C++ testbenches (e.g., using CRTP templates) that always call trace() then fail to compile. The user currently works around this by always enabling --trace and then disabling it at runtime via VerilatedContext::traceEverOn(false).
2. Verilog Feature: Tracing support (VCD/FST) in generated C++ API; not tied to a specific Verilog construct.
3. Phase Analysis: Elaboration (C++ code generation stage; the issue is an interface difference in generated code, not a runtime execution problem).

### Testcase (Verilog)
```verilog
module top;
endmodule
```

### Affected_Files (C/C++)
[]