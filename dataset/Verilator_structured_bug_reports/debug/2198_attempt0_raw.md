### Summary
In Verilator 4.030, runtime VCD waveform dumping stops working compared to 4.028.

### Description
1. Observed Behavior: After upgrading from Verilator 4.028 to 4.030, VCD files are no longer produced (waveform dumping ceases), while the same design and top-level C++ harness worked in 4.028. Rolling back to 4.028 restores VCD dumping.
2. Verilog Feature: Run-time VCD tracing via Verilator’s C++ tracing infrastructure (VM_TRACE/VerilatedVcd), not a Verilog system task.
3. Phase Analysis: VVP Runtime Execution (simulation/runtime tracing integration and control).

### Testcase (Verilog)
```verilog
module top;
    reg clk = 0;
    reg [3:0] cnt = 0;

    always #5 clk = ~clk;

    always @(posedge clk) begin
        cnt <= cnt + 1;
    end

    initial begin
        repeat (16) @(posedge clk);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]