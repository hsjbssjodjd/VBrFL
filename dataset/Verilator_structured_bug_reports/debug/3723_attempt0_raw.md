### Summary
When compiling with Verilator and overriding a parameter via the -G option, the overridden parameter is not present in the generated FST waveform, indicating missing parameter tracing.

### Description
1. Observed Behavior: Parameters that are overridden at compile time using the -G flag do not appear in the FST waveform output. Non-overridden parameters are expected to appear (with --trace-params), but overridden ones are missing entirely.
2. Verilog Feature: Module parameters (compile-time constants) and command-line parameter override (-G), specifically their inclusion in FST waveform tracing.
3. Phase Analysis: Elaboration. The issue likely occurs during parameter propagation and trace symbol generation at compile/elaboration time rather than during parsing or runtime execution.

### Testcase (Verilog)
```verilog
module top;
    parameter P = 1;  // Will be overridden via -G P=...
    parameter Q = 2;  // Not overridden
    reg [31:0] y;
    initial begin
        y = P + Q;
        #1 $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]