### Summary
Verilator v5 may incorrectly schedule events when a DPI export updates a clock and is invoked from a DPI import called by SystemVerilog, leading to misordered clock updates and incorrect simulation behavior.

### Description
1. Observed Behavior: When a SystemVerilog DPI import (called from SV code) invokes a DPI export that drives a clock signal (or a signal feeding a clock), the scheduler may misorder the updates. This can cause clock edges to be seen in the wrong region/order, potentially missing or misfiring posedge-triggered logic and producing incorrect simulation results.

2. Verilog Feature: SystemVerilog DPI-C interactions (import/export) combined with clocked logic (e.g., always_ff @(posedge clk)).

3. Phase Analysis: Elaboration. The issue stems from compile-time scheduling/partitioning (e.g., V3SchedPartition not accounting for DPI imports calling DPI exports that set clocks), which then leads to incorrect runtime event ordering.

### Testcase (Verilog)
```verilog
module top;
    logic clk = 0;
    logic q = 0;

    // Exported SV function that drives a clock (or a signal feeding a clock)
    export "DPI-C" function sv_set_clk;
    function void sv_set_clk(bit v);
        clk = v;  // Drives the clock from DPI export
    endfunction

    // Imported DPI function that (in C) will call sv_set_clk()
    import "DPI-C" function void c_call();

    // Clocked logic sensitive to the clock driven by the DPI export
    always_ff @(posedge clk) q <= ~q;

    initial begin
        // In C, c_call() should call sv_set_clk(1) then sv_set_clk(0)
        c_call();
        #1 $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]