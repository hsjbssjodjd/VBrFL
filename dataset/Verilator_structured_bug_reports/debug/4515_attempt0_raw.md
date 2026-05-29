### Summary
Verilator incorrectly interprets relative file paths with double slashes (e.g., .//adc.v) as absolute root paths, causing a false "file not found" error.

### Description
1. Observed Behavior: Invoking Verilator with a source file path containing a double slash (e.g., .//adc.v) results in the error "File not found: /adc.v". Using a single slash (./adc.v) works correctly. This indicates the path normalization erroneously converts .//adc.v to /adc.v.
2. Verilog Feature: Command-line source file path handling (no specific Verilog construct involved; the Verilog content is irrelevant to the failure).
3. Phase Analysis: Parsing phase (front-end file opening and path normalization before actual source parsing).

### Testcase (Verilog)
```verilog
module adc;
endmodule
```

### Affected_Files (C/C++)
[]