### Summary
Icarus Verilog fails to parse Vivado-generated inline attributes when the attribute’s string literal uses a backslash-newline line continuation.

### Description
1. Observed Behavior: Compilation fails due to a parse/lexing error when encountering a string literal in an inline attribute that is split across lines using a backslash-newline (e.g., "NUM_WRI\\<newline>TE_THREADS"). The backslash-newline within the quoted string confuses the compiler and causes it to reject the source.
2. Verilog Feature: SystemVerilog inline attributes using the (* ... *) syntax with a string literal value; the string contains a backslash-newline line continuation inside the quotes.
3. Phase Analysis: Parsing.

### Testcase (Verilog)
```verilog
module top;
    (* X_INTERFACE_PARAMETER = "NUM_WRI\
TE_THREADS 1" *)
    wire a;
endmodule
```

### Affected_Files (C/C++)
[]