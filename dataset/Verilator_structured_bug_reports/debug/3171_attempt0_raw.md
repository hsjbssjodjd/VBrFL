### Summary
The EOFNEWLINE warning is incorrectly triggered on Verilog source files that use DOS/Windows (CRLF) line endings.

### Description
1. Observed Behavior: Verilator emits an EOFNEWLINE warning erroneously when processing files with DOS (CRLF) line endings, reporting a missing newline at end-of-file even though a proper CRLF newline is present.
2. Verilog Feature: General source file handling and end-of-line detection; not tied to a specific Verilog construct.
3. Phase Analysis: Parsing (lexical/file input handling).

### Testcase (Verilog)
```verilog
module top;
endmodule
```

### Affected_Files (C/C++)
[]