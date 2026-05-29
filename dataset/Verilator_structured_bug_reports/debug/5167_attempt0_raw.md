### Summary
Segmentation fault occurs during FST/VCD tracing when rerunning a simulation using the default global VerilatedContext, due to a heap-use-after-free.

### Description
- Observed Behavior: When a Verilated design is constructed as a local (stack) object and traced (FST/VCD), the first run completes and cleanup occurs (including trace close). On a subsequent run within the same process using the default global VerilatedContext, the program segfaults. AddressSanitizer reports a heap-use-after-free in VerilatedModel::contextp() called from VerilatedTrace::addModel(), indicating the default context or related trace state was freed and later reused.
- Verilog Feature: Waveform tracing (FST/VCD dumping of signals).
- Phase Analysis: VVP Runtime Execution (simulation runtime/tracing initialization and model association).

### Testcase (Verilog)
```verilog
module top;
    reg clk;
    reg [3:0] counter;

    initial begin
        clk = 0;
        counter = 0;
        repeat (8) begin
            #1 clk = ~clk;
            if (clk) counter <= counter + 1;
        end
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
["include/verilated.h", "include/verilated_trace_imp.h"]