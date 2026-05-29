### Summary
Verilator’s public_on/off pragmas fail to expose signals for VPI access unless at least one wire is individually marked as verilator public.

### Description
1. Observed Behavior: When using Verilator’s public_on/off pragmas to expose signals for VPI access, no signals are actually exposed unless at least one signal is also explicitly marked with the individual /*verilator public*/ attribute. This makes public_on/off ineffective on its own.
2. Verilog Feature: Verilator-specific pragmas/comments for signal visibility control: /*verilator public_on*/, /*verilator public_off*/, and /*verilator public*/; and VPI access to internal signals.
3. Phase Analysis: Elaboration (code generation/attribute processing) is the most likely phase where the bug occurs, as it affects how signals are marked for public exposure rather than parsing or runtime behavior.

### Testcase (Verilog)
```verilog
module top;
    /*verilator public_on*/
    wire a;
    reg  b;
    assign a = b;
    initial b = 1'b1;
    /*verilator public_off*/
endmodule
```

### Affected_Files (C/C++)
[]