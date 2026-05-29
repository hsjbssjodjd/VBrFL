### Summary
Running iverilog with an empty -P parameter value (e.g., -P foo.PARAM=) causes a crash with an assertion failure instead of a clear “invalid parameter value” error.

### Description
1. Observed Behavior: When the -P option is provided with an empty parameter value, iverilog aborts with an assertion failure: “lexor.lex: verinum* make_unsized_dec(const char*): Assertion `isdigit(*ptr)' failed,” rather than reporting a user-friendly error.
2. Verilog Feature: Command-line parameter override of module parameters using the -P option.
3. Phase Analysis: Parsing. The failure occurs during lexical analysis of the parameter value string provided via -P, before elaboration or runtime execution.

### Testcase (Verilog)
```verilog
module foo #(parameter PARAM = 0) ();
endmodule
```

### Affected_Files (C/C++)
[]