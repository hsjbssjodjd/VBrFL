### Summary
Icarus Verilog misclassifies unquoted -P parameter values containing the letter "e" as real numbers, leading to incorrect parameter evaluation (e.g., "true" becomes 0.0).

### Description
1. Observed Behavior: When overriding a module parameter via the command line using an unquoted value that contains the letter "e" (e.g., -Pm.p=true), Icarus Verilog parses the value as a floating-point number and evaluates it to 0.000 instead of treating it as a string or rejecting it as non-numeric.
2. Verilog Feature: Module parameter override via the -P command-line option, parameter type inference, and $display output.
3. Phase Analysis: Elaboration — the incorrect behavior occurs during parameter value resolution from the -P override before simulation (not at VVP runtime).

### Testcase (Verilog)
```verilog
module m #(parameter p = 0);
  initial $display(p);
endmodule
```

### Affected_Files (C/C++)
[]