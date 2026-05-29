### Summary
Verilator fails to reject illegal use of a genvar in a continuous assignment, leading to generation of inconsistent C++ output and a subsequent build error.

### Description
- Observed Behavior: The compiler accepts SystemVerilog code that uses a genvar in a continuous assignment, then emits C++ that references a non-existent member (makerchip__DOT__top__DOT__g). The native C++ compilation fails with errors like “has no member named 'makerchip__DOT__top__DOT__g'”.
- Verilog Feature: SystemVerilog genvar used outside of a generate construct, specifically within a continuous assignment with a reduction operator (assign sig = | g;).
- Phase Analysis: Elaboration. The semantic misuse of genvar is not detected during elaboration, allowing code generation to proceed and produce invalid C++ that fails at the back-end compilation stage.

### Testcase (Verilog)
```verilog
module top;
    genvar g;
    logic sig;
    assign sig = |g;
endmodule
```

### Affected_Files (C/C++)
["Vmakerchip__ALL.cpp", "Vmakerchip___024root__DepSet_h19d90021__0__Slow.cpp", "Vmakerchip__Trace__0__Slow.cpp"]