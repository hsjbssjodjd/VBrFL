### Summary
Verilator 5.001 (development revision v4.228-185-g7b07cf912) crashes with a segmentation fault on Ubuntu 22.04.

### Description
- Observed Behavior: Running Verilator on the provided project causes a segmentation fault with the specified devel revision; no diagnostic message or specific construct is detailed in the report.
- Verilog Feature: Unspecified; the failing project likely uses SystemVerilog constructs, but the report does not identify a particular feature.
- Phase Analysis: The failure most likely occurs during the compilation/elaboration phase rather than during simulation runtime.

### Testcase (Verilog)
```verilog
module top;
endmodule
```

### Affected_Files (C/C++)
[]