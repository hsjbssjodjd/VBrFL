### Summary
A recent commit introduced an uninitialized variable in the FST tracing support code, causing g++ to emit -Wmaybe-uninitialized warnings or treat them as errors when compiling user-generated C++ from Verilator.

### Description
1. Observed Behavior: When compiling Verilator-generated C++ code, g++ reports a -Wmaybe-uninitialized warning for the local variable varDir in VerilatedFst::declare within verilated_fst_c.cpp. In some build configurations that treat warnings as errors, this becomes a fatal compilation error.
2. Verilog Feature: FST waveform tracing of signal ports (tracing input/output/inout directions).
3. Phase Analysis: Elaboration (C++ code generation and subsequent compilation of support and generated C++ code).

### Testcase (Verilog)
```verilog
module top(input logic a, output logic y);
    assign y = a;
endmodule
```

### Affected_Files (C/C++)
["include/verilated_fst_c.cpp"]