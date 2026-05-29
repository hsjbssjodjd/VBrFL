### Summary
The vvp runtime incorrectly parses the IVERILOG_VPI_MODULE_PATH environment variable, causing broken VPI module search paths due to wrong separators on Windows and an off-by-one substring length issue.

### Description
1. Observed Behavior: The IVERILOG_VPI_MODULE_PATH environment variable is parsed incorrectly. On Windows, using ':' as a separator causes paths like "C:\..." to be split improperly. On all platforms, the path token extraction appears to drop the final character of directory entries unless they end with a trailing '/' or '\' (off-by-one), leading to incorrect module path entries and failure to locate VPI modules.
2. Verilog Feature: VPI extension loading (VPI module search path via environment variable).
3. Phase Analysis: VVP Runtime Execution.

### Testcase (Verilog)
```verilog
module top;
  initial $finish;
endmodule
```

### Affected_Files (C/C++)
["vvp/vpi_modules.cc"]