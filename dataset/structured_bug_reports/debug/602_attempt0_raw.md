### Summary
Cross-compiled Windows build embeds wrong compiler names in iverilog-vpi.exe and misparses multiple source filenames, causing VPI build failures.

### Description
- Observed Behavior:
  - When iverilog-vpi.exe built via cross-compilation is run on Windows, it fails with “unable to locate MinGW” because the generated config sets IVERILOG_VPI_CC/CXX to the cross-compiler names (e.g., x86_64-w64-mingw32.shared-gcc/g++), which are not present on the target host.
  - When compiling a VPI module with multiple C sources (e.g., "myhdl.c myhdl_table.c"), iverilog-vpi.exe constructs an incorrect object filename by using the entire argument string to derive the .o name, resulting in a target like "myhdl.c myhdl_table.o". GCC then errors with “fatal error: input file 'myhdl.c' is the same as output file”.
  - The likely cause is in driver-vpi/main.c where object filename derivation uses ptr1 (the full input string) instead of src (the current source token). Replacing ptr1 with src fixes the object name generation.
- Verilog Feature:
  - VPI (PLI) co-simulation support and its build tooling (iverilog-vpi), not a specific Verilog syntax/construct.
- Phase Analysis:
  - VVP Runtime Execution: The failure occurs when invoking the external VPI build driver at runtime on the target system (outside core parsing/elaboration/optimization, but during the runtime toolchain step to build VPI modules).

### Testcase (Verilog)
```verilog
module top;
  initial $finish;
endmodule
```

### Affected_Files (C/C++)
["driver-vpi/main.c", "driver-vpi/config.h"]