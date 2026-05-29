### Summary
Verilator’s DECLFILENAME lint warning incorrectly attributes the file’s module name check to an undefined black-box submodule (e.g., BUFGMUX) instantiated inside the file’s actual module, producing a spurious filename mismatch warning.

### Description
1. Observed Behavior:
   - Verilator emits a DECLFILENAME warning stating that the filename (e.g., prim_xilinx_clock_mux2.sv) does not match the NOTFOUNDMODULE name (e.g., BUFGMUX), even though the file’s top-level module name correctly matches the filename. The warning erroneously ties the filename to an undefined instantiated submodule rather than the actual module declared in the file.

2. Verilog Feature:
   - Module instantiation of a vendor primitive/black-box module that is not defined in the compilation (undefined external module).

3. Phase Analysis:
   - Elaboration: The issue arises during module reference resolution/linking, where an undefined instantiated module is classified as NOTFOUNDMODULE and the filename-to-module-name lint check is mistakenly applied to that unresolved submodule instead of the declared module in the file.

4. Additional Notes:
   - The file is compiled but the implementation may be conditionally unused via generate constructs; however, the warning occurs regardless due to the unresolved submodule instantiation.

### Testcase (Verilog)
```verilog
module prim_xilinx_clock_mux2;
  // Instantiation of an undefined/black-box module triggers the misattributed filename warning.
  BUFGMUX bufgmux_i();
endmodule
```

### Affected_Files (C/C++)
[]