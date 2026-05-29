### Summary
FST waveform output fails to preserve original vector range annotations for packed vectors with a non-zero LSB, causing signals like logic [31:2] to appear as [29:0].

### Description
1. Observed Behavior: In FST dumps, Verilator names signals by node and index but does not include the original vector range. A signal declared as logic [31:2] addr is shown in the FST as [29:0], losing the non-zero LSB annotation. As a result, GTKWave cannot use range fill to pad the lower bits with zeros, forcing manual calculation of byte addresses.
2. Verilog Feature: SystemVerilog packed vector declaration with non-zero LSB index (logic [MSB:LSB]).
3. Phase Analysis: VVP Runtime Execution (waveform dumping/tracing output during simulation).

### Testcase (Verilog)
```verilog
module top;
    logic [31:2] addr;
    initial begin
        addr = 30'h3FFFFFFF;
        #1 addr = 30'h0;
    end
endmodule
```

### Affected_Files (C/C++)
[]