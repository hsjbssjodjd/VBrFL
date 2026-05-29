### Summary
Verilator emits an incorrect COMBDLY warning for a non-blocking assignment inside an always_latch block, despite SystemVerilog allowing this usage.

### Description
- Observed Behavior: Verilator prints a COMBDLY lint warning stating “Delayed assignments (<=) in non-clocked (non flop or latch) block; suggest blocking assignments (=)” for code using a non-blocking assignment within an always_latch block. This is spurious because an always_latch block is a latch context where non-blocking assignments are valid per the SystemVerilog standard.
- Verilog Feature: SystemVerilog always_latch procedural block with a non-blocking assignment (<=).
- Phase Analysis: Elaboration (compile-time lint/semantic analysis), where the tool classifies procedural blocks and checks assignment styles.

### Testcase (Verilog)
```verilog
module top(input logic ck, input logic d, output logic q);
    always_latch
        if (ck) q <= d;
endmodule
```

### Affected_Files (C/C++)
[]