### Summary
Verilator incorrectly substitutes macro arguments inside string literals, leading to wrong simulation output.

### Description
1. Observed Behavior: When a macro with parameters expands to a string literal containing the parameter name (e.g., "foo foo foo"), Verilator replaces occurrences of the parameter name inside the string with the actual argument, producing outputs like "bar bar bar" instead of the literal "foo foo foo".
2. Verilog Feature: SystemVerilog preprocessor macros with arguments and their interaction with string literals; specifically, prohibition of macro and argument substitution inside string literals (per IEEE 1800-2017 §22.5.1).
3. Phase Analysis: Parsing (preprocessing/macro expansion stage before or during lexing). The issue arises in the preprocessor’s handling of tokenization and substitution within string literals, not during elaboration or runtime.

### Testcase (Verilog)
```verilog
`define M(arg) "arg arg arg"

module top;
  initial begin
    $display(`M(bar));  // Should print: foo foo foo (no substitution inside string)
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]